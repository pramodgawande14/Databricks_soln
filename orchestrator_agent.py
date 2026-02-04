"""
Orchestrator Agent
Manages sequential execution of all agents
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger
from base_agent import BaseAgent
from session_manager import session_manager
from monitoring_agent import MonitoringAgent
from network_check_agent import NetworkCheckAgent
from notification_agent import NotificationAgent


class OrchestratorAgent(BaseAgent):
    """
    Orchestrator Agent - Manages execution flow of all agents
    Executes agents sequentially according to defined workflow
    """
    
    def __init__(self):
        system_prompt = """You are an Orchestrator Agent responsible for managing the execution of multiple AI agents.
Your role is to:
1. Coordinate sequential execution of agents
2. Pass data between agents
3. Monitor execution status
4. Handle errors and failures gracefully
5. Ensure all agents complete successfully
6. Provide comprehensive execution summary

You manage the following agents:
- Monitoring Agent: Reads and analyzes data from Databricks
- Network Check Agent: Analyzes network and system health
- Notification Agent: Sends consolidated notifications

Execution sequence:
1. Monitoring Agent
2. Network Check Agent
3. Notification Agent (receives inputs from previous agents)"""

        super().__init__(name="OrchestratorAgent", system_prompt=system_prompt)
        
        # Initialize managed agents
        self.monitoring_agent = MonitoringAgent()
        self.network_check_agent = NetworkCheckAgent()
        self.notification_agent = NotificationAgent()
        
        # Execution sequence
        self.execution_sequence = [
            'monitoring',
            'network_check',
            'notification'
        ]
    
    def execute(
        self,
        execution_config: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute orchestrated workflow
        
        Args:
            execution_config: Configuration for execution
            **kwargs: Additional parameters
            
        Returns:
            Orchestration results
        """
        try:
            # Initialize session for orchestration
            session_id = self.initialize_session(
                metadata={
                    'execution_type': 'orchestrated',
                    'started_at': datetime.now().isoformat()
                }
            )
            
            self.update_state({
                'status': 'executing',
                'sequence': self.execution_sequence
            })
            
            logger.info(f"Orchestrator starting execution with session: {session_id}")
            
            results = {
                'orchestrator': self.name,
                'session_id': session_id,
                'status': 'success',
                'execution_sequence': self.execution_sequence,
                'agent_results': {},
                'started_at': datetime.now().isoformat(),
                'completed_at': None
            }
            
            config = execution_config or {}
            
            # Execute agents sequentially
            monitoring_results = None
            network_check_results = None
            
            # Step 1: Execute Monitoring Agent
            if 'monitoring' in self.execution_sequence:
                logger.info("Step 1: Executing Monitoring Agent")
                monitoring_results = self._execute_monitoring_agent(
                    session_id,
                    config.get('monitoring', {})
                )
                results['agent_results']['monitoring'] = monitoring_results
            
            # Step 2: Execute Network Check Agent
            if 'network_check' in self.execution_sequence:
                logger.info("Step 2: Executing Network Check Agent")
                network_check_results = self._execute_network_check_agent(
                    session_id,
                    config.get('network_check', {})
                )
                results['agent_results']['network_check'] = network_check_results
            
            # Step 3: Execute Notification Agent
            if 'notification' in self.execution_sequence:
                logger.info("Step 3: Executing Notification Agent")
                notification_results = self._execute_notification_agent(
                    session_id,
                    monitoring_results,
                    network_check_results,
                    config.get('notification', {})
                )
                results['agent_results']['notification'] = notification_results
            
            # Generate execution summary
            summary = self._generate_execution_summary(results)
            results['summary'] = summary
            results['completed_at'] = datetime.now().isoformat()
            
            # Update orchestrator state
            self.update_state({
                'status': 'completed',
                'execution_summary': summary
            })
            
            # Mark session as complete
            session_manager.complete_session(session_id, 'completed')
            
            logger.info(f"Orchestrator execution completed successfully")
            return results
        
        except Exception as e:
            logger.error(f"Orchestrator execution failed: {e}")
            self.update_state({'status': 'failed', 'error': str(e)})
            
            if self.session_id:
                session_manager.complete_session(self.session_id, 'failed')
            
            return {
                'orchestrator': self.name,
                'status': 'failed',
                'error': str(e),
                'session_id': self.session_id
            }
    
    def _execute_monitoring_agent(
        self,
        session_id: str,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute Monitoring Agent
        
        Args:
            session_id: Session ID
            config: Monitoring configuration
            
        Returns:
            Monitoring results
        """
        try:
            self.monitoring_agent.initialize_session(session_id)
            
            # Execute monitoring
            results = self.monitoring_agent.execute(
                sql_query=config.get('sql_query'),
                table_name=config.get('table_name'),
                analysis_type=config.get('analysis_type', 'general')
            )
            
            logger.info(f"Monitoring Agent completed: {results.get('status')}")
            return results
        
        except Exception as e:
            logger.error(f"Monitoring Agent failed: {e}")
            return {
                'agent': 'MonitoringAgent',
                'status': 'failed',
                'error': str(e)
            }
    
    def _execute_network_check_agent(
        self,
        session_id: str,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute Network Check Agent
        
        Args:
            session_id: Session ID
            config: Network check configuration
            
        Returns:
            Network check results
        """
        try:
            self.network_check_agent.initialize_session(session_id)
            
            # Execute network check
            results = self.network_check_agent.execute(
                primary_table=config.get('primary_table'),
                additional_table=config.get('additional_table'),
                custom_query=config.get('custom_query')
            )
            
            logger.info(f"Network Check Agent completed: {results.get('status')}")
            return results
        
        except Exception as e:
            logger.error(f"Network Check Agent failed: {e}")
            return {
                'agent': 'NetworkCheckAgent',
                'status': 'failed',
                'error': str(e),
                'notifications': []
            }
    
    def _execute_notification_agent(
        self,
        session_id: str,
        monitoring_results: Optional[Dict[str, Any]],
        network_check_results: Optional[Dict[str, Any]],
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute Notification Agent
        
        Args:
            session_id: Session ID
            monitoring_results: Results from monitoring agent
            network_check_results: Results from network check agent
            config: Notification configuration
            
        Returns:
            Notification results
        """
        try:
            self.notification_agent.initialize_session(session_id)
            
            # Execute notification
            results = self.notification_agent.execute(
                monitoring_results=monitoring_results,
                network_check_results=network_check_results,
                recipients=config.get('recipients')
            )
            
            logger.info(f"Notification Agent completed: {results.get('status')}")
            return results
        
        except Exception as e:
            logger.error(f"Notification Agent failed: {e}")
            return {
                'agent': 'NotificationAgent',
                'status': 'failed',
                'error': str(e),
                'notifications_sent': 0
            }
    
    def _generate_execution_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate execution summary using LLM
        
        Args:
            results: Orchestration results
            
        Returns:
            Execution summary
        """
        summary_prompt = f"""Generate an executive summary of the following AI agent execution:

Session ID: {results.get('session_id')}
Execution Sequence: {', '.join(results.get('execution_sequence', []))}

Agent Results:
{self._format_results_for_summary(results.get('agent_results', {}))}

Provide:
1. Overall status
2. Key findings from each agent
3. Number of issues detected
4. Number of notifications sent
5. Any failures or errors
6. Recommendations for follow-up

Keep the summary concise and actionable."""

        summary_text = self.call_llm(summary_prompt)
        
        # Extract key metrics
        agent_results = results.get('agent_results', {})
        
        return {
            'summary_text': summary_text,
            'total_agents_executed': len(agent_results),
            'successful_agents': sum(1 for r in agent_results.values() if r.get('status') == 'success'),
            'failed_agents': sum(1 for r in agent_results.values() if r.get('status') == 'failed'),
            'notifications_sent': agent_results.get('notification', {}).get('notifications_sent', 0),
            'issues_detected': agent_results.get('network_check', {}).get('issues_detected', False)
        }
    
    def _format_results_for_summary(self, agent_results: Dict[str, Any]) -> str:
        """
        Format agent results for summary generation
        
        Args:
            agent_results: Dictionary of agent results
            
        Returns:
            Formatted string
        """
        formatted = []
        
        for agent_name, results in agent_results.items():
            formatted.append(f"\n{agent_name.upper()} AGENT:")
            formatted.append(f"  Status: {results.get('status', 'unknown')}")
            
            if results.get('status') == 'failed':
                formatted.append(f"  Error: {results.get('error', 'Unknown error')}")
            else:
                # Add agent-specific details
                if agent_name == 'monitoring':
                    formatted.append(f"  Rows Analyzed: {results.get('row_count', 0)}")
                    formatted.append(f"  Insights: {len(results.get('insights', []))}")
                elif agent_name == 'network_check':
                    formatted.append(f"  Issues Detected: {results.get('issues_detected', False)}")
                    formatted.append(f"  Notifications Generated: {len(results.get('notifications', []))}")
                elif agent_name == 'notification':
                    formatted.append(f"  Notifications Created: {results.get('notifications_created', 0)}")
                    formatted.append(f"  Notifications Sent: {results.get('notifications_sent', 0)}")
        
        return '\n'.join(formatted)
    
    def get_execution_status(self, session_id: str) -> Dict[str, Any]:
        """
        Get execution status for a session
        
        Args:
            session_id: Session ID
            
        Returns:
            Execution status
        """
        session = session_manager.get_session(session_id)
        
        if not session:
            return {
                'status': 'not_found',
                'message': f'Session {session_id} not found'
            }
        
        return {
            'session_id': session_id,
            'status': session.get('status'),
            'created_at': session.get('created_at'),
            'agent_states': session.get('agent_states', {}),
            'execution_log': session.get('execution_log', [])
        }


# Singleton instance
orchestrator = OrchestratorAgent()
