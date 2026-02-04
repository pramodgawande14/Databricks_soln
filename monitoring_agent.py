"""
Monitoring Agent
Reads data from Databricks using user-provided SQL queries
"""
from typing import Dict, Any, Optional
from loguru import logger
from base_agent import BaseAgent
from databricks_tools import databricks_client
from config import config


class MonitoringAgent(BaseAgent):
    """
    Monitoring Agent - Executes user-provided SQL queries and analyzes data
    """
    
    def __init__(self):
        system_prompt = """You are a Monitoring Agent specialized in analyzing data from Databricks.
Your role is to:
1. Execute user-provided SQL queries on Databricks tables
2. Analyze the results for patterns, trends, and anomalies
3. Provide insights based on the data
4. Prepare data summaries for notification purposes

You have access to catalog 'AA' and schema 'BB' by default.
Always provide clear, actionable insights from the data."""

        super().__init__(name="MonitoringAgent", system_prompt=system_prompt)
        self.catalog = config.monitoring.catalog
        self.schema = config.monitoring.schema
    
    def execute(
        self,
        sql_query: Optional[str] = None,
        table_name: Optional[str] = None,
        analysis_type: str = 'general',
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute monitoring tasks
        
        Args:
            sql_query: User-provided SQL query
            table_name: Table to monitor (if no query provided)
            analysis_type: Type of analysis to perform
            **kwargs: Additional parameters
            
        Returns:
            Monitoring results with data and analysis
        """
        try:
            self.update_state({'status': 'executing', 'analysis_type': analysis_type})
            
            results = {
                'agent': self.name,
                'status': 'success',
                'analysis_type': analysis_type,
                'data': None,
                'analysis': None,
                'insights': []
            }
            
            # Execute query
            if sql_query:
                logger.info(f"Executing user-provided SQL query")
                df = self.execute_databricks_query(sql_query)
                results['data'] = df.to_dict('records') if df is not None else []
                results['row_count'] = len(df) if df is not None else 0
                results['query'] = sql_query
            
            elif table_name:
                # Generate default monitoring query
                full_table = databricks_client.get_full_table_name(
                    self.catalog, 
                    self.schema, 
                    table_name
                )
                
                logger.info(f"Monitoring table: {full_table}")
                
                # Get basic statistics
                stats = databricks_client.get_table_statistics(
                    self.catalog,
                    self.schema,
                    table_name
                )
                results['statistics'] = stats
                
                # Get sample data
                sample = databricks_client.get_sample_data(
                    self.catalog,
                    self.schema,
                    table_name,
                    limit=100
                )
                results['data'] = sample['sample_data']
                results['row_count'] = sample['row_count']
            
            else:
                raise ValueError("Either sql_query or table_name must be provided")
            
            # Analyze data using LLM
            if results['data']:
                analysis_prompt = f"""Analyze the following data and provide insights:

Analysis Type: {analysis_type}
Data Summary:
- Row Count: {results.get('row_count', 0)}
- Sample Data: {str(results['data'][:5])}

Provide:
1. Key observations
2. Potential issues or anomalies
3. Recommendations for action
4. Summary suitable for notification"""

                analysis = self.call_llm(analysis_prompt)
                results['analysis'] = analysis
                
                # Extract insights
                insights = self._extract_insights(analysis)
                results['insights'] = insights
            
            # Update state
            self.update_state({
                'status': 'completed',
                'last_execution': str(results),
                'row_count': results.get('row_count', 0)
            })
            
            logger.info(f"Monitoring Agent completed successfully")
            return results
        
        except Exception as e:
            logger.error(f"Monitoring Agent execution failed: {e}")
            self.update_state({'status': 'failed', 'error': str(e)})
            return {
                'agent': self.name,
                'status': 'failed',
                'error': str(e)
            }
    
    def _extract_insights(self, analysis: str) -> list:
        """
        Extract key insights from analysis
        
        Args:
            analysis: Analysis text from LLM
            
        Returns:
            List of insights
        """
        # Simple extraction - could be enhanced
        insights = []
        lines = analysis.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and (
                line.startswith('-') or 
                line.startswith('•') or 
                line[0].isdigit() and line[1] == '.'
            ):
                insights.append(line.lstrip('-•0123456789. '))
        
        return insights[:10]  # Limit to top 10 insights
    
    def monitor_table_health(
        self,
        table_name: str,
        timestamp_column: str,
        metric_column: str,
        lookback_hours: int = 24
    ) -> Dict[str, Any]:
        """
        Monitor table health with time series analysis
        
        Args:
            table_name: Table to monitor
            timestamp_column: Timestamp column name
            metric_column: Metric column to analyze
            lookback_hours: Hours to look back
            
        Returns:
            Health monitoring results
        """
        try:
            health_data = databricks_client.analyse_time_series_health(
                self.catalog,
                self.schema,
                table_name,
                timestamp_column,
                metric_column,
                lookback_hours
            )
            
            # Generate health report using LLM
            health_prompt = f"""Generate a health report for the following time series data:

Status: {health_data['status']}
Health Score: {health_data.get('health_score', 'N/A')}
Average Records/Hour: {health_data.get('avg_records_per_hour', 'N/A')}
Recent Record Count: {health_data.get('recent_record_count', 'N/A')}

Provide a brief assessment and recommendations."""

            report = self.call_llm(health_prompt)
            
            return {
                'health_data': health_data,
                'report': report,
                'status': health_data['status']
            }
        
        except Exception as e:
            logger.error(f"Health monitoring failed: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
