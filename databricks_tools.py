"""
Databricks Client and Tools for AI Agents
Provides comprehensive data access and analysis capabilities
"""
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd
from databricks.sdk import WorkspaceClient
from databricks.sql import connect
from loguru import logger
from config import config


class DatabricksClient:
    """
    Databricks client for executing queries and managing data
    """
    
    def __init__(self):
        self.workspace_client = WorkspaceClient(
            host=config.databricks.host,
            token=config.databricks.token
        )
        self.connection = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Databricks SQL"""
        try:
            self.connection = connect(
                server_hostname=config.databricks.host.replace("https://", ""),
                http_path=f"/sql/1.0/warehouses/{config.databricks.cluster_id}",
                access_token=config.databricks.token
            )
            logger.info("Connected to Databricks SQL")
        except Exception as e:
            logger.error(f"Failed to connect to Databricks: {e}")
            raise
    
    def execute_query(self, query: str, fetch_all: bool = True) -> Optional[pd.DataFrame]:
        """
        Execute SQL query and return results as DataFrame
        
        Args:
            query: SQL query to execute
            fetch_all: Whether to fetch all results
            
        Returns:
            DataFrame with query results or None if error
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query)
            
            if fetch_all:
                columns = [desc[0] for desc in cursor.description]
                data = cursor.fetchall()
                df = pd.DataFrame(data, columns=columns)
                cursor.close()
                logger.info(f"Query executed successfully, returned {len(df)} rows")
                return df
            else:
                cursor.close()
                logger.info("Query executed successfully (no fetch)")
                return None
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            logger.error(f"Query: {query}")
            raise
    
    def get_full_table_name(self, catalog: str, schema: str, table: str) -> str:
        """
        Construct full table name with catalog, schema, and table
        
        Args:
            catalog: Catalog name
            schema: Schema name
            table: Table name
            
        Returns:
            Full table name in format catalog.schema.table
        """
        return f"{catalog}.{schema}.{table}"
    
    def list_tables(self, catalog: str, schema: str) -> List[str]:
        """
        List all tables in a given catalog and schema
        
        Args:
            catalog: Catalog name
            schema: Schema name
            
        Returns:
            List of table names
        """
        query = f"SHOW TABLES IN {catalog}.{schema}"
        df = self.execute_query(query)
        return df['tableName'].tolist() if df is not None else []
    
    def describe_table(self, catalog: str, schema: str, table: str) -> Dict[str, Any]:
        """
        Get detailed table description including columns and types
        
        Args:
            catalog: Catalog name
            schema: Schema name
            table: Table name
            
        Returns:
            Dictionary with table metadata
        """
        full_table_name = self.get_full_table_name(catalog, schema, table)
        query = f"DESCRIBE TABLE EXTENDED {full_table_name}"
        df = self.execute_query(query)
        
        if df is None:
            return {}
        
        columns = []
        for _, row in df.iterrows():
            if row['col_name'] and not row['col_name'].startswith('#'):
                columns.append({
                    'name': row['col_name'],
                    'type': row['data_type'],
                    'comment': row.get('comment', '')
                })
        
        return {
            'catalog': catalog,
            'schema': schema,
            'table': table,
            'full_name': full_table_name,
            'columns': columns
        }
    
    def get_sample_data(self, catalog: str, schema: str, table: str, limit: int = 10) -> Dict[str, Any]:
        """
        Get sample data from table with column information
        
        Args:
            catalog: Catalog name
            schema: Schema name
            table: Table name
            limit: Number of rows to fetch
            
        Returns:
            Dictionary with sample data and column info
        """
        full_table_name = self.get_full_table_name(catalog, schema, table)
        
        # Get table description
        table_info = self.describe_table(catalog, schema, table)
        
        # Get sample data
        query = f"SELECT * FROM {full_table_name} LIMIT {limit}"
        df = self.execute_query(query)
        
        return {
            'table_info': table_info,
            'sample_data': df.to_dict('records') if df is not None else [],
            'row_count': len(df) if df is not None else 0
        }
    
    def get_table_statistics(self, catalog: str, schema: str, table: str) -> Dict[str, Any]:
        """
        Get table statistics including row count and size
        
        Args:
            catalog: Catalog name
            schema: Schema name
            table: Table name
            
        Returns:
            Dictionary with table statistics
        """
        full_table_name = self.get_full_table_name(catalog, schema, table)
        
        # Get row count
        count_query = f"SELECT COUNT(*) as row_count FROM {full_table_name}"
        count_df = self.execute_query(count_query)
        row_count = count_df['row_count'].iloc[0] if count_df is not None else 0
        
        # Get table details
        detail_query = f"DESCRIBE DETAIL {full_table_name}"
        detail_df = self.execute_query(detail_query)
        
        stats = {
            'row_count': row_count,
            'table_name': full_table_name
        }
        
        if detail_df is not None and len(detail_df) > 0:
            stats.update({
                'size_bytes': detail_df['sizeInBytes'].iloc[0] if 'sizeInBytes' in detail_df.columns else 0,
                'num_files': detail_df['numFiles'].iloc[0] if 'numFiles' in detail_df.columns else 0,
                'created_at': str(detail_df['createdAt'].iloc[0]) if 'createdAt' in detail_df.columns else None
            })
        
        return stats
    
    def analyse_time_series_health(
        self, 
        catalog: str, 
        schema: str, 
        table: str, 
        timestamp_column: str,
        metric_column: str,
        lookback_hours: int = 24
    ) -> Dict[str, Any]:
        """
        Analyse time series data health and trends
        
        Args:
            catalog: Catalog name
            schema: Schema name
            table: Table name
            timestamp_column: Column containing timestamps
            metric_column: Column to analyze
            lookback_hours: Hours to look back
            
        Returns:
            Dictionary with time series analysis
        """
        full_table_name = self.get_full_table_name(catalog, schema, table)
        
        query = f"""
        SELECT 
            DATE_TRUNC('hour', {timestamp_column}) as hour_bucket,
            COUNT(*) as record_count,
            AVG({metric_column}) as avg_value,
            MIN({metric_column}) as min_value,
            MAX({metric_column}) as max_value,
            STDDEV({metric_column}) as stddev_value
        FROM {full_table_name}
        WHERE {timestamp_column} >= CURRENT_TIMESTAMP - INTERVAL {lookback_hours} HOURS
        GROUP BY DATE_TRUNC('hour', {timestamp_column})
        ORDER BY hour_bucket DESC
        """
        
        df = self.execute_query(query)
        
        if df is None or len(df) == 0:
            return {'status': 'no_data', 'message': 'No data found in specified time range'}
        
        # Calculate health metrics
        avg_records_per_hour = df['record_count'].mean()
        recent_record_count = df.iloc[0]['record_count']
        health_score = (recent_record_count / avg_records_per_hour * 100) if avg_records_per_hour > 0 else 0
        
        return {
            'status': 'healthy' if health_score > 70 else 'degraded' if health_score > 30 else 'critical',
            'health_score': round(health_score, 2),
            'avg_records_per_hour': round(avg_records_per_hour, 2),
            'recent_record_count': recent_record_count,
            'time_series_data': df.to_dict('records'),
            'lookback_hours': lookback_hours
        }
    
    def detect_anomalies(
        self, 
        catalog: str, 
        schema: str, 
        table: str,
        metric_column: str,
        timestamp_column: str,
        threshold_std: float = 3.0
    ) -> Dict[str, Any]:
        """
        Detect anomalies in metric data using statistical methods
        
        Args:
            catalog: Catalog name
            schema: Schema name
            table: Table name
            metric_column: Column to check for anomalies
            timestamp_column: Timestamp column
            threshold_std: Standard deviation threshold
            
        Returns:
            Dictionary with anomaly detection results
        """
        full_table_name = self.get_full_table_name(catalog, schema, table)
        
        query = f"""
        WITH stats AS (
            SELECT 
                AVG({metric_column}) as mean_value,
                STDDEV({metric_column}) as std_value
            FROM {full_table_name}
            WHERE {timestamp_column} >= CURRENT_TIMESTAMP - INTERVAL 24 HOURS
        )
        SELECT 
            t.{timestamp_column},
            t.{metric_column},
            s.mean_value,
            s.std_value,
            ABS(t.{metric_column} - s.mean_value) / s.std_value as z_score
        FROM {full_table_name} t
        CROSS JOIN stats s
        WHERE t.{timestamp_column} >= CURRENT_TIMESTAMP - INTERVAL 24 HOURS
        AND ABS(t.{metric_column} - s.mean_value) / s.std_value > {threshold_std}
        ORDER BY t.{timestamp_column} DESC
        LIMIT 100
        """
        
        df = self.execute_query(query)
        
        if df is None or len(df) == 0:
            return {
                'anomalies_found': False,
                'count': 0,
                'message': 'No anomalies detected'
            }
        
        return {
            'anomalies_found': True,
            'count': len(df),
            'anomalies': df.to_dict('records'),
            'threshold_std': threshold_std
        }
    
    def get_error_summary(
        self, 
        catalog: str, 
        schema: str, 
        table: str,
        error_column: str = 'error_message',
        timestamp_column: str = 'timestamp',
        lookback_hours: int = 24
    ) -> Dict[str, Any]:
        """
        Get summary of errors from logs or error tables
        
        Args:
            catalog: Catalog name
            schema: Schema name
            table: Table name
            error_column: Column containing error messages
            timestamp_column: Timestamp column
            lookback_hours: Hours to look back
            
        Returns:
            Dictionary with error summary
        """
        full_table_name = self.get_full_table_name(catalog, schema, table)
        
        query = f"""
        SELECT 
            {error_column},
            COUNT(*) as error_count,
            MIN({timestamp_column}) as first_occurrence,
            MAX({timestamp_column}) as last_occurrence
        FROM {full_table_name}
        WHERE {timestamp_column} >= CURRENT_TIMESTAMP - INTERVAL {lookback_hours} HOURS
        AND {error_column} IS NOT NULL
        GROUP BY {error_column}
        ORDER BY error_count DESC
        LIMIT 50
        """
        
        df = self.execute_query(query)
        
        if df is None or len(df) == 0:
            return {
                'has_errors': False,
                'total_errors': 0,
                'message': 'No errors found in specified time range'
            }
        
        total_errors = df['error_count'].sum()
        
        return {
            'has_errors': True,
            'total_errors': int(total_errors),
            'unique_errors': len(df),
            'top_errors': df.to_dict('records'),
            'lookback_hours': lookback_hours
        }
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Databricks connection closed")


# Singleton instance
databricks_client = DatabricksClient()
