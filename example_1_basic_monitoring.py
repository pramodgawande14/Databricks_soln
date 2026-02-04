"""
Example 1: Basic Table Monitoring
Demonstrates simple table monitoring with health checks
"""
import sys
sys.path.insert(0, '..')

from monitoring_agent import MonitoringAgent
from loguru import logger

def main():
    logger.info("Example 1: Basic Table Monitoring")
    logger.info("=" * 60)
    
    # Initialize monitoring agent
    agent = MonitoringAgent()
    session_id = agent.initialize_session(
        metadata={'example': 'basic_monitoring'}
    )
    
    logger.info(f"Session ID: {session_id}")
    
    # Example 1a: Query-based monitoring
    logger.info("\n1a. Query-based monitoring:")
    
    query = """
    SELECT 
        location,
        COUNT(*) as event_count,
        MAX(timestamp) as last_event
    FROM AA.BB.event_logs
    WHERE timestamp >= CURRENT_TIMESTAMP - INTERVAL 1 HOUR
    GROUP BY location
    """
    
    results = agent.execute(
        sql_query=query,
        analysis_type='location_analysis'
    )
    
    logger.info(f"Status: {results['status']}")
    logger.info(f"Rows analyzed: {results.get('row_count', 0)}")
    logger.info(f"Insights: {len(results.get('insights', []))}")
    
    if results.get('insights'):
        logger.info("\nKey Insights:")
        for insight in results['insights'][:3]:
            logger.info(f"  - {insight}")
    
    # Example 1b: Table health monitoring
    logger.info("\n1b. Table health monitoring:")
    
    health_results = agent.monitor_table_health(
        table_name='transaction_logs',
        timestamp_column='created_at',
        metric_column='amount',
        lookback_hours=24
    )
    
    logger.info(f"Health Status: {health_results['status']}")
    if 'health_data' in health_results:
        logger.info(f"Health Score: {health_results['health_data'].get('health_score', 'N/A')}")
    
    # Get execution summary
    summary = agent.get_execution_summary()
    logger.info(f"\nExecution Summary:")
    logger.info(f"  Agent: {summary['agent_name']}")
    logger.info(f"  Status: {summary['status']}")
    
    logger.info("=" * 60)
    logger.info("Example completed successfully!")

if __name__ == "__main__":
    main()
