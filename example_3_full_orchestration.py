"""
Example 3: Full Orchestrated Execution
Demonstrates complete workflow with all agents
"""
import sys
sys.path.insert(0, '..')

from orchestrator_agent import orchestrator
from loguru import logger

def main():
    logger.info("Example 3: Full Orchestrated Execution")
    logger.info("=" * 60)
    
    # Define execution configuration
    execution_config = {
        'monitoring': {
            # Option 1: Use SQL query
            'sql_query': """
                SELECT 
                    DATE_TRUNC('hour', timestamp) as hour,
                    location,
                    COUNT(*) as error_count,
                    AVG(response_time) as avg_response_time
                FROM AA.BB.application_logs
                WHERE timestamp >= CURRENT_TIMESTAMP - INTERVAL 6 HOURS
                    AND severity IN ('ERROR', 'CRITICAL')
                GROUP BY DATE_TRUNC('hour', timestamp), location
                ORDER BY hour DESC
            """,
            'analysis_type': 'error_trend_analysis'
            
            # Option 2: Use table name
            # 'table_name': 'application_logs',
            # 'analysis_type': 'general'
        },
        
        'network_check': {
            'primary_table': 'network_metrics',      # From AA.BB
            'additional_table': 'call_center_status', # From TT.PP
            
            # Optional: Custom query for detailed analysis
            'custom_query': """
                SELECT 
                    location_id,
                    SUM(dropped_calls) as total_dropped,
                    AVG(network_latency) as avg_latency
                FROM TT.PP.call_quality_metrics
                WHERE timestamp >= CURRENT_TIMESTAMP - INTERVAL 1 HOUR
                GROUP BY location_id
                HAVING total_dropped > 5 OR avg_latency > 200
            """
        },
        
        'notification': {
            # Override recipients for this execution
            'recipients': [
                'callcenter.manager1@company.com',
                'callcenter.manager2@company.com',
                'it.support@company.com'
            ]
        }
    }
    
    # Execute orchestrated workflow
    logger.info("\nStarting orchestrated execution...")
    logger.info("This will execute agents in sequence:")
    logger.info("  1. Monitoring Agent")
    logger.info("  2. Network Check Agent")
    logger.info("  3. Notification Agent")
    logger.info("")
    
    results = orchestrator.execute(execution_config=execution_config)
    
    # Display results
    logger.info("\n" + "=" * 60)
    logger.info("EXECUTION RESULTS")
    logger.info("=" * 60)
    
    logger.info(f"\nSession ID: {results.get('session_id')}")
    logger.info(f"Overall Status: {results.get('status')}")
    logger.info(f"Started: {results.get('started_at')}")
    logger.info(f"Completed: {results.get('completed_at')}")
    
    # Display agent results
    logger.info("\nAgent Execution Results:")
    for agent_name, agent_result in results.get('agent_results', {}).items():
        logger.info(f"\n  {agent_name.upper()}:")
        logger.info(f"    Status: {agent_result.get('status')}")
        
        if agent_name == 'monitoring':
            logger.info(f"    Rows Analyzed: {agent_result.get('row_count', 0)}")
            logger.info(f"    Insights Found: {len(agent_result.get('insights', []))}")
        
        elif agent_name == 'network_check':
            logger.info(f"    Issues Detected: {agent_result.get('issues_detected', False)}")
            logger.info(f"    Notifications Generated: {len(agent_result.get('notifications', []))}")
        
        elif agent_name == 'notification':
            logger.info(f"    Notifications Created: {agent_result.get('notifications_created', 0)}")
            logger.info(f"    Notifications Sent: {agent_result.get('notifications_sent', 0)}")
    
    # Display execution summary
    if 'summary' in results:
        logger.info("\n" + "=" * 60)
        logger.info("EXECUTION SUMMARY")
        logger.info("=" * 60)
        
        summary = results['summary']
        
        logger.info(f"\nTotal Agents: {summary.get('total_agents_executed', 0)}")
        logger.info(f"Successful: {summary.get('successful_agents', 0)}")
        logger.info(f"Failed: {summary.get('failed_agents', 0)}")
        logger.info(f"Issues Detected: {summary.get('issues_detected', False)}")
        logger.info(f"Notifications Sent: {summary.get('notifications_sent', 0)}")
        
        logger.info(f"\nSummary:")
        logger.info("-" * 60)
        logger.info(summary.get('summary_text', 'No summary available'))
    
    logger.info("\n" + "=" * 60)
    
    # Check execution status
    if results.get('status') == 'success':
        logger.info("✓ Example completed successfully!")
    else:
        logger.error("✗ Example completed with errors")
        if 'error' in results:
            logger.error(f"Error: {results['error']}")
    
    logger.info("=" * 60)

if __name__ == "__main__":
    main()
