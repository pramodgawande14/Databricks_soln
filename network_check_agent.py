"""
Network Check Agent
Analyzes network and system issues from Databricks data
"""
from typing import Dict, Any, List, Optional
from loguru import logger
from base_agent import BaseAgent
from databricks_tools import databricks_client
from config import config


class NetworkCheckAgent(BaseAgent):
    """
    Network Check Agent - Analyzes network and system health
    Prepares notifications for call center location managers
    """
    
    def __init__(self):
        system_prompt = """You are a Network Check Agent specialized in analyzing network and system health.
Your role is to:
1. Analyze data from Databricks tables for network and system issues
2. Identify patterns indicating network problems, outages, or degraded performance
3. Correlate data across multiple sources to detect systemic issues
4. Prepare clear, actionable notifications for call center location managers
5. Prioritize issues by severity and impact

You have access to:
- Primary catalog 'AA' and schema 'BB'
- Additional catalog 'TT' and schema 'PP'

Focus on:
- Network connectivity issues
- System performance degradation
- Error patterns and anomalies
- Call center location-specific problems
- Time-based trends

Provide notifications that are:
- Clear and concise
- Action-oriented
- Severity-labeled (Critical, High, Medium, Low)
- Location-specific when applicable"""

        super().__init__(name="NetworkCheckAgent", system_prompt=system_prompt)
        self.catalog = config.network_check.catalog
        self.schema = config.network_check.schema
        self.additional_catalog = config.network_check.additional_catalog
        self.additional_schema = config.network_check.additional_schema
    
    def execute(
        self,
        primary_table: Optional[str] = None,
        additional_table: Optional[str] = None,
        custom_query: Optional[str] = None,
        analysis_params: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute network check analysis
        
        Args:
            primary_table: Table in primary catalog/schema
            additional_table: Table in additional catalog/schema
            custom_query: Custom SQL query
            analysis_params: Additional analysis parameters
            **kwargs: Additional parameters
            
        Returns:
            Network check results with notifications
        """
        try:
            self.update_state({'status': 'executing'})
            
            results = {
                'agent': self.name,
                'status': 'success',
                'issues_detected': False,
                'notifications': [],
                'data_analyzed': {}
            }
            
            # Collect data from primary source
            if primary_table:
                primary_data = self._analyze_primary_source(primary_table)
                results['data_analyzed']['primary'] = primary_data
            
            # Collect data from additional source
            if additional_table:
                additional_data = self._analyze_additional_source(additional_table)
                results['data_analyzed']['additional'] = additional_data
            
            # Execute custom query if provided
            if custom_query:
                custom_data = self.execute_databricks_query(custom_query)
                results['data_analyzed']['custom'] = custom_data.to_dict('records') if custom_data is not None else []
            
            # Analyze for network and system issues
            analysis = self._perform_network_analysis(
                results['data_analyzed'],
                analysis_params or {}
            )
            
            results['analysis'] = analysis
            results['issues_detected'] = analysis['has_issues']
            
            # Generate notifications
            if analysis['has_issues']:
                notifications = self._generate_notifications(analysis)
                results['notifications'] = notifications
            
            # Update state
            self.update_state({
                'status': 'completed',
                'issues_detected': results['issues_detected'],
                'notification_count': len(results['notifications'])
            })
            
            logger.info(f"Network Check Agent completed: {len(results['notifications'])} notifications generated")
            return results
        
        except Exception as e:
            logger.error(f"Network Check Agent execution failed: {e}")
            self.update_state({'status': 'failed', 'error': str(e)})
            return {
                'agent': self.name,
                'status': 'failed',
                'error': str(e),
                'notifications': []
            }
    
    def _analyze_primary_source(self, table_name: str) -> Dict[str, Any]:
        """
        Analyze data from primary source (catalog AA, schema BB)
        
        Args:
            table_name: Table name
            
        Returns:
            Analysis results
        """
        logger.info(f"Analyzing primary source: {table_name}")
        
        # Get error summary
        try:
            errors = databricks_client.get_error_summary(
                self.catalog,
                self.schema,
                table_name,
                lookback_hours=24
            )
        except:
            errors = {'has_errors': False, 'total_errors': 0}
        
        # Get sample data
        sample = databricks_client.get_sample_data(
            self.catalog,
            self.schema,
            table_name,
            limit=100
        )
        
        return {
            'table': f"{self.catalog}.{self.schema}.{table_name}",
            'errors': errors,
            'sample_data': sample['sample_data'][:10],
            'row_count': sample['row_count']
        }
    
    def _analyze_additional_source(self, table_name: str) -> Dict[str, Any]:
        """
        Analyze data from additional source (catalog TT, schema PP)
        
        Args:
            table_name: Table name
            
        Returns:
            Analysis results
        """
        logger.info(f"Analyzing additional source: {table_name}")
        
        # Get statistics
        stats = databricks_client.get_table_statistics(
            self.additional_catalog,
            self.additional_schema,
            table_name
        )
        
        # Get sample data
        sample = databricks_client.get_sample_data(
            self.additional_catalog,
            self.additional_schema,
            table_name,
            limit=50
        )
        
        return {
            'table': f"{self.additional_catalog}.{self.additional_schema}.{table_name}",
            'statistics': stats,
            'sample_data': sample['sample_data'][:10],
            'row_count': sample['row_count']
        }
    
    def _perform_network_analysis(
        self,
        data_sources: Dict[str, Any],
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Perform network and system analysis using LLM
        
        Args:
            data_sources: Collected data from various sources
            params: Analysis parameters
            
        Returns:
            Analysis results
        """
        # Prepare analysis prompt
        analysis_prompt = f"""Analyze the following data for network and system issues:

Data Sources:
{self._format_data_for_analysis(data_sources)}

Analysis Parameters:
{params}

Identify:
1. Network connectivity issues
2. System performance problems
3. Error patterns and anomalies
4. Location-specific issues (if applicable)
5. Severity of each issue (Critical, High, Medium, Low)

For each issue found, provide:
- Issue description
- Severity level
- Affected locations (if identifiable)
- Recommended actions
- Time frame (when issue started/detected)

Format your response as a structured analysis."""

        analysis_text = self.call_llm(analysis_prompt)
        
        # Parse analysis to determine if issues exist
        has_issues = any(
            keyword in analysis_text.lower()
            for keyword in ['critical', 'high', 'issue', 'problem', 'error', 'outage', 'degraded']
        )
        
        return {
            'has_issues': has_issues,
            'analysis_text': analysis_text,
            'data_sources_analyzed': list(data_sources.keys())
        }
    
    def _format_data_for_analysis(self, data_sources: Dict[str, Any]) -> str:
        """
        Format data sources for LLM analysis
        
        Args:
            data_sources: Data sources to format
            
        Returns:
            Formatted string
        """
        formatted = []
        
        for source_name, source_data in data_sources.items():
            if isinstance(source_data, dict):
                formatted.append(f"\n{source_name.upper()} SOURCE:")
                for key, value in source_data.items():
                    if isinstance(value, list):
                        formatted.append(f"  {key}: {len(value)} records")
                    else:
                        formatted.append(f"  {key}: {value}")
            elif isinstance(source_data, list):
                formatted.append(f"\n{source_name.upper()}: {len(source_data)} records")
        
        return '\n'.join(formatted)
    
    def _generate_notifications(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate notifications for call center location managers
        
        Args:
            analysis: Analysis results
            
        Returns:
            List of notification objects
        """
        notification_prompt = f"""Based on the following analysis, generate notifications for call center location managers:

{analysis['analysis_text']}

Generate notifications that include:
1. Subject line (clear and concise)
2. Severity level (Critical, High, Medium, Low)
3. Issue summary
4. Affected locations (if applicable)
5. Recommended actions
6. Contact information for support

Format each notification as a separate item.
Generate 1-5 notifications based on the issues found."""

        notifications_text = self.call_llm(notification_prompt)
        
        # Parse notifications (simplified parsing)
        notifications = self._parse_notifications(notifications_text, analysis)
        
        return notifications
    
    def _parse_notifications(self, notifications_text: str, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parse notification text into structured notifications
        
        Args:
            notifications_text: Generated notification text
            analysis: Original analysis
            
        Returns:
            List of structured notifications
        """
        # Simple parsing - in production, this would be more sophisticated
        notifications = []
        
        # Split by common delimiters
        sections = notifications_text.split('\n\n')
        
        for i, section in enumerate(sections):
            if len(section.strip()) > 50:  # Minimum content length
                notification = {
                    'id': f"NOTIF_{i+1}",
                    'severity': self._extract_severity(section),
                    'subject': self._extract_subject(section),
                    'body': section.strip(),
                    'generated_by': self.name,
                    'timestamp': logger._core.handlers[0]._sink._file.name if logger._core.handlers else ''
                }
                notifications.append(notification)
        
        # Ensure at least one notification if issues detected
        if not notifications and analysis['has_issues']:
            notifications.append({
                'id': 'NOTIF_DEFAULT',
                'severity': 'Medium',
                'subject': 'Network/System Issues Detected',
                'body': analysis['analysis_text'][:500],
                'generated_by': self.name,
                'timestamp': ''
            })
        
        return notifications
    
    def _extract_severity(self, text: str) -> str:
        """Extract severity level from text"""
        text_lower = text.lower()
        if 'critical' in text_lower:
            return 'Critical'
        elif 'high' in text_lower:
            return 'High'
        elif 'medium' in text_lower:
            return 'Medium'
        elif 'low' in text_lower:
            return 'Low'
        return 'Medium'
    
    def _extract_subject(self, text: str) -> str:
        """Extract subject line from text"""
        lines = text.split('\n')
        for line in lines:
            if 'subject' in line.lower():
                return line.split(':', 1)[1].strip() if ':' in line else line.strip()
        
        # Default subject
        return text.split('\n')[0][:100] if text else "System Issue Alert"
