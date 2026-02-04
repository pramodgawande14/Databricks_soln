"""
Example 4: Using Databricks Tools Directly
Demonstrates direct usage of Databricks client tools
"""
import sys
sys.path.insert(0, '..')

from databricks_tools import databricks_client
from loguru import logger
import pandas as pd

def main():
    logger.info("Example 4: Using Databricks Tools Directly")
    logger.info("=" * 60)
    
    catalog = 'AA'
    schema = 'BB'
    
    # Example 1: List all tables
    logger.info("\n1. Listing all tables:")
    try:
        tables = databricks_client.list_tables(catalog, schema)
        logger.info(f"Found {len(tables)} tables in {catalog}.{schema}:")
        for table in tables[:5]:  # Show first 5
            logger.info(f"  - {table}")
        if len(tables) > 5:
            logger.info(f"  ... and {len(tables) - 5} more")
    except Exception as e:
        logger.error(f"Error listing tables: {e}")
    
    # Example 2: Describe a table
    logger.info("\n2. Describing table structure:")
    try:
        table_name = 'system_logs'  # Replace with your table
        description = databricks_client.describe_table(catalog, schema, table_name)
        
        logger.info(f"Table: {description['full_name']}")
        logger.info(f"Columns ({len(description['columns'])}):")
        for col in description['columns'][:5]:
            logger.info(f"  - {col['name']: <20} {col['type']}")
    except Exception as e:
        logger.error(f"Error describing table: {e}")
    
    # Example 3: Get sample data
    logger.info("\n3. Getting sample data:")
    try:
        sample = databricks_client.get_sample_data(
            catalog, schema, table_name, limit=5
        )
        
        logger.info(f"Sample data ({sample['row_count']} rows):")
        if sample['sample_data']:
            df = pd.DataFrame(sample['sample_data'])
            logger.info(f"\n{df.to_string()}")
    except Exception as e:
        logger.error(f"Error getting sample data: {e}")
    
    # Example 4: Get table statistics
    logger.info("\n4. Getting table statistics:")
    try:
        stats = databricks_client.get_table_statistics(catalog, schema, table_name)
        
        logger.info(f"Table: {stats['table_name']}")
        logger.info(f"Row Count: {stats.get('row_count', 'N/A'):,}")
        logger.info(f"Size (bytes): {stats.get('size_bytes', 'N/A'):,}")
        logger.info(f"Number of Files: {stats.get('num_files', 'N/A')}")
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
    
    # Example 5: Execute custom query
    logger.info("\n5. Executing custom query:")
    try:
        query = f"""
        SELECT 
            COUNT(*) as total_records,
            COUNT(DISTINCT location) as unique_locations,
            MIN(timestamp) as earliest_record,
            MAX(timestamp) as latest_record
        FROM {catalog}.{schema}.{table_name}
        """
        
        df = databricks_client.execute_query(query)
        
        if df is not None and len(df) > 0:
            logger.info("Query results:")
            logger.info(f"\n{df.to_string()}")
    except Exception as e:
        logger.error(f"Error executing query: {e}")
    
    # Example 6: Analyze time series health
    logger.info("\n6. Analyzing time series health:")
    try:
        health = databricks_client.analyse_time_series_health(
            catalog=catalog,
            schema=schema,
            table=table_name,
            timestamp_column='timestamp',
            metric_column='response_time',
            lookback_hours=24
        )
        
        logger.info(f"Health Status: {health.get('status', 'unknown')}")
        logger.info(f"Health Score: {health.get('health_score', 'N/A')}")
        logger.info(f"Avg Records/Hour: {health.get('avg_records_per_hour', 'N/A')}")
        logger.info(f"Recent Count: {health.get('recent_record_count', 'N/A')}")
    except Exception as e:
        logger.error(f"Error analyzing time series: {e}")
    
    # Example 7: Detect anomalies
    logger.info("\n7. Detecting anomalies:")
    try:
        anomalies = databricks_client.detect_anomalies(
            catalog=catalog,
            schema=schema,
            table=table_name,
            metric_column='response_time',
            timestamp_column='timestamp',
            threshold_std=3.0
        )
        
        logger.info(f"Anomalies Found: {anomalies.get('anomalies_found', False)}")
        logger.info(f"Count: {anomalies.get('count', 0)}")
        
        if anomalies.get('anomalies_found'):
            logger.info("\nSample anomalies:")
            df_anomalies = pd.DataFrame(anomalies['anomalies'][:3])
            logger.info(f"\n{df_anomalies.to_string()}")
    except Exception as e:
        logger.error(f"Error detecting anomalies: {e}")
    
    # Example 8: Get error summary
    logger.info("\n8. Getting error summary:")
    try:
        errors = databricks_client.get_error_summary(
            catalog=catalog,
            schema=schema,
            table=table_name,
            error_column='error_message',
            timestamp_column='timestamp',
            lookback_hours=24
        )
        
        logger.info(f"Has Errors: {errors.get('has_errors', False)}")
        logger.info(f"Total Errors: {errors.get('total_errors', 0)}")
        logger.info(f"Unique Error Types: {errors.get('unique_errors', 0)}")
        
        if errors.get('has_errors') and errors.get('top_errors'):
            logger.info("\nTop errors:")
            for error in errors['top_errors'][:3]:
                logger.info(f"  - {error.get('error_message', 'N/A')[:50]}...")
                logger.info(f"    Count: {error.get('error_count', 0)}")
    except Exception as e:
        logger.error(f"Error getting error summary: {e}")
    
    logger.info("\n" + "=" * 60)
    logger.info("Example completed!")
    logger.info("=" * 60)

if __name__ == "__main__":
    main()
