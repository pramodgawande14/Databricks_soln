"""
Main Application Entry Point
Demonstrates usage of the Databricks AI Agent solution
"""
import sys
from pathlib import Path
from loguru import logger
from config import config
from orchestrator_agent import orchestrator


def setup_logging():
    """Configure logging"""
    # Remove default logger
    logger.remove()
    
    # Add console logger
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=config.logging.level
    )
    
    # Add file logger
    log_file = Path(config.logging.log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        config.logging.log_file,
        rotation="10 MB",
        retention="7 days",
        level=config.logging.level
    )


def example_execution_1():
    """
    Example 1: Basic monitoring and notification
    """
    logger.info("=" * 80)
    logger.info("Example 1: Basic Monitoring and Notification")
    logger.info("=" * 80)
    
    execution_config = {
        'monitoring': {
            'table_name': 'system_logs',  # Replace with actual table name
            'analysis_type': 'error_analysis'
        },
        'network_check': {
            'primary_table': 'network_metrics',  # Replace with actual table name
            'additional_table': 'call_center_status'  # Replace with actual table name
        },
        'notification': {
            'recipients': ['manager1@company.com', 'manager2@company.com']
        }
    }
    
    results = orchestrator.execute(execution_config=execution_config)
    
    logger.info("=" * 80)
    logger.info("Execution Summary:")
    logger.info(f"Session ID: {results.get('session_id')}")
    logger.info(f"Status: {results.get('status')}")
    logger.info(f"Notifications Sent: {results.get('summary', {}).get('notifications_sent', 0)}")
    logger.info("=" * 80)
    
    return results


def example_execution_2():
    """
    Example 2: Custom SQL query monitoring
    """
    logger.info("=" * 80)
    logger.info("Example 2: Custom SQL Query Monitoring")
    logger.info("=" * 80)
    
    # Custom SQL query to monitor specific metrics
    custom_query = """
    SELECT 
        location,
        COUNT(*) as error_count,
        AVG(response_time) as avg_response_time
    FROM AA.BB.system_logs
    WHERE timestamp >= CURRENT_TIMESTAMP - INTERVAL 1 HOUR
    GROUP BY location
    HAVING error_count > 10
    """
    
    execution_config = {
        'monitoring': {
            'sql_query': custom_query,
            'analysis_type': 'location_performance'
        },
        'network_check': {
            'custom_query': """
            SELECT * FROM TT.PP.network_health
            WHERE status != 'healthy'
            AND timestamp >= CURRENT_TIMESTAMP - INTERVAL 2 HOURS
            """
        },
        'notification': {
            'recipients': None  # Use configured recipients
        }
    }
    
    results = orchestrator.execute(execution_config=execution_config)
    
    logger.info("=" * 80)
    logger.info("Execution completed")
    logger.info("=" * 80)
    
    return results


def example_execution_3():
    """
    Example 3: Monitoring specific tables with health checks
    """
    logger.info("=" * 80)
    logger.info("Example 3: Table Health Monitoring")
    logger.info("=" * 80)
    
    # This example demonstrates monitoring multiple aspects
    from monitoring_agent import MonitoringAgent
    
    monitoring = MonitoringAgent()
    monitoring.initialize_session()
    
    # Monitor table health
    health_results = monitoring.monitor_table_health(
        table_name='transaction_logs',
        timestamp_column='created_at',
        metric_column='transaction_count',
        lookback_hours=24
    )
    
    logger.info(f"Health Status: {health_results.get('status')}")
    logger.info(f"Health Report: {health_results.get('report', '')[:200]}")
    
    return health_results


def main():
    """Main application entry point"""
    # Setup logging
    setup_logging()
    
    logger.info("Starting Databricks AI Agent Solution")
    logger.info(f"LLM Model: {config.llm.model}")
    logger.info(f"Databricks Host: {config.databricks.host}")
    
    try:
        # Run example execution
        # Uncomment the example you want to run
        
        # results = example_execution_1()
        # results = example_execution_2()
        # results = example_execution_3()
        
        # Or create your own custom execution
        logger.info("To run the agent solution, uncomment one of the example executions in main()")
        logger.info("Or create your own custom execution configuration")
        
        # Example: Quick test
        logger.info("\nRunning quick test execution...")
        test_config = {
            'monitoring': {
                'table_name': 'test_table',
                'analysis_type': 'general'
            }
        }
        
        # Note: This will fail if the table doesn't exist, which is expected
        # Replace with your actual table names
        logger.info("Note: Replace table names in the examples with your actual Databricks tables")
        
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)
    
    logger.info("Application completed")


if __name__ == "__main__":
    main()
