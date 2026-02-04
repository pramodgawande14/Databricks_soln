"""
Example 2: Network Health Check
Demonstrates network and system health analysis
"""
import sys
sys.path.insert(0, '..')

from network_check_agent import NetworkCheckAgent
from loguru import logger

def main():
    logger.info("Example 2: Network Health Check")
    logger.info("=" * 60)
    
    # Initialize network check agent
    agent = NetworkCheckAgent()
    session_id = agent.initialize_session(
        metadata={'example': 'network_check'}
    )
    
    logger.info(f"Session ID: {session_id}")
    
    # Execute network check
    logger.info("\nAnalyzing network and system health...")
    
    results = agent.execute(
        primary_table='system_metrics',      # From catalog AA, schema BB
        additional_table='network_status',   # From catalog TT, schema PP
        analysis_params={
            'severity_threshold': 'medium',
            'lookback_hours': 2
        }
    )
    
    logger.info(f"\nStatus: {results['status']}")
    logger.info(f"Issues Detected: {results['issues_detected']}")
    
    # Display data sources analyzed
    if 'data_analyzed' in results:
        logger.info("\nData Sources Analyzed:")
        for source, data in results['data_analyzed'].items():
            logger.info(f"  {source}: {type(data)}")
    
    # Display notifications generated
    if results.get('notifications'):
        logger.info(f"\nNotifications Generated: {len(results['notifications'])}")
        
        for i, notification in enumerate(results['notifications'], 1):
            logger.info(f"\n  Notification {i}:")
            logger.info(f"    ID: {notification.get('id')}")
            logger.info(f"    Severity: {notification.get('severity')}")
            logger.info(f"    Subject: {notification.get('subject')}")
            logger.info(f"    Body Preview: {notification.get('body', '')[:100]}...")
    else:
        logger.info("\nNo issues detected - system healthy!")
    
    # Display analysis summary
    if 'analysis' in results:
        logger.info("\nAnalysis Summary:")
        logger.info(f"  Has Issues: {results['analysis'].get('has_issues')}")
        logger.info(f"  Sources Analyzed: {results['analysis'].get('data_sources_analyzed')}")
    
    logger.info("=" * 60)
    logger.info("Example completed successfully!")

if __name__ == "__main__":
    main()
