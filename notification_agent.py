"""
Notification Agent
Collects inputs from other agents and sends email notifications
"""
from typing import Dict, Any, List, Optional
from loguru import logger
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from base_agent import BaseAgent
from config import config


class NotificationAgent(BaseAgent):
    """
    Notification Agent - Sends email notifications based on inputs from other agents
    """
    
    def __init__(self):
        system_prompt = """You are a Notification Agent specialized in creating and sending notifications.
Your role is to:
1. Collect inputs from Monitoring Agent and Network Check Agent
2. Consolidate information into clear, actionable notifications
3. Format notifications appropriately for different recipients
4. Send notifications via email to configured recipients
5. Track notification delivery status

Notification guidelines:
- Use clear, professional language
- Prioritize information by importance
- Include actionable recommendations
- Provide context and severity levels
- Format for easy scanning and quick comprehension"""

        super().__init__(name="NotificationAgent", system_prompt=system_prompt)
        self.sendgrid_client = None
        self._initialize_sendgrid()
    
    def _initialize_sendgrid(self):
        """Initialize SendGrid client"""
        try:
            if config.email.sendgrid_api_key:
                self.sendgrid_client = SendGridAPIClient(config.email.sendgrid_api_key)
                logger.info("SendGrid client initialized")
            else:
                logger.warning("SendGrid API key not configured, email sending disabled")
        except Exception as e:
            logger.error(f"Failed to initialize SendGrid: {e}")
    
    def execute(
        self,
        monitoring_results: Optional[Dict[str, Any]] = None,
        network_check_results: Optional[Dict[str, Any]] = None,
        agent_sufficiency_results: Optional[Dict[str, Any]] = None,
        custom_notifications: Optional[List[Dict[str, Any]]] = None,
        recipients: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute notification sending
        
        Args:
            monitoring_results: Results from Monitoring Agent
            network_check_results: Results from Network Check Agent
            agent_sufficiency_results: Results from Agent Sufficiency Check Agent
            custom_notifications: Custom notification list
            recipients: Email recipients (override config)
            **kwargs: Additional parameters
            
        Returns:
            Notification execution results
        """
        try:
            self.update_state({'status': 'executing'})
            
            results = {
                'agent': self.name,
                'status': 'success',
                'notifications_created': 0,
                'notifications_sent': 0,
                'notifications': [],
                'errors': []
            }
            
            # Collect all notifications
            all_notifications = []
            
            # Add custom notifications
            if custom_notifications:
                all_notifications.extend(custom_notifications)
            
            # Extract notifications from monitoring results
            if monitoring_results:
                monitoring_notifs = self._extract_monitoring_notifications(monitoring_results)
                all_notifications.extend(monitoring_notifs)
            
            # Extract notifications from network check results
            if network_check_results:
                network_notifs = network_check_results.get('notifications', [])
                all_notifications.extend(network_notifs)
            
            # Extract notifications from agent sufficiency results
            if agent_sufficiency_results:
                sufficiency_notifs = self._extract_sufficiency_notifications(agent_sufficiency_results)
                all_notifications.extend(sufficiency_notifs)
            
            results['notifications_created'] = len(all_notifications)
            results['notifications'] = all_notifications
            
            # Consolidate and send notifications
            if all_notifications:
                consolidated = self._consolidate_notifications(all_notifications)
                
                # Determine recipients
                target_recipients = recipients or config.email.to_emails
                
                # Send consolidated notification
                if target_recipients and target_recipients[0]:  # Check if not empty
                    sent_count = self._send_notifications(consolidated, target_recipients)
                    results['notifications_sent'] = sent_count
                else:
                    logger.warning("No recipients configured, skipping email send")
                    results['notifications_sent'] = 0
                    results['errors'].append("No recipients configured")
            
            # Update state
            self.update_state({
                'status': 'completed',
                'notifications_created': results['notifications_created'],
                'notifications_sent': results['notifications_sent']
            })
            
            logger.info(f"Notification Agent completed: {results['notifications_sent']} notifications sent")
            return results
        
        except Exception as e:
            logger.error(f"Notification Agent execution failed: {e}")
            self.update_state({'status': 'failed', 'error': str(e)})
            return {
                'agent': self.name,
                'status': 'failed',
                'error': str(e),
                'notifications_created': 0,
                'notifications_sent': 0
            }
    
    def _extract_monitoring_notifications(self, monitoring_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract notifications from monitoring results
        
        Args:
            monitoring_results: Monitoring agent results
            
        Returns:
            List of notifications
        """
        notifications = []
        
        if monitoring_results.get('insights'):
            notification = {
                'id': 'MONITORING_SUMMARY',
                'severity': 'Medium',
                'subject': 'Data Monitoring Summary',
                'body': f"""Monitoring Agent Results:

Row Count: {monitoring_results.get('row_count', 'N/A')}
Analysis Type: {monitoring_results.get('analysis_type', 'general')}

Key Insights:
{chr(10).join('- ' + insight for insight in monitoring_results['insights'][:5])}

Full Analysis:
{monitoring_results.get('analysis', '')[:500]}
""",
                'generated_by': 'MonitoringAgent'
            }
            notifications.append(notification)
        
        return notifications
    
    def _extract_sufficiency_notifications(self, sufficiency_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract notifications from agent sufficiency results
        
        Args:
            sufficiency_results: Agent sufficiency check results
            
        Returns:
            List of notifications
        """
        # Placeholder for agent sufficiency implementation
        notifications = []
        
        if sufficiency_results.get('issues'):
            notification = {
                'id': 'SUFFICIENCY_CHECK',
                'severity': 'High',
                'subject': 'Agent Sufficiency Issues Detected',
                'body': str(sufficiency_results.get('issues', '')),
                'generated_by': 'AgentSufficiencyAgent'
            }
            notifications.append(notification)
        
        return notifications
    
    def _consolidate_notifications(self, notifications: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Consolidate multiple notifications into a single comprehensive notification
        
        Args:
            notifications: List of notification objects
            
        Returns:
            Consolidated notification
        """
        if not notifications:
            return {}
        
        # Group by severity
        severity_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3}
        sorted_notifs = sorted(
            notifications,
            key=lambda x: severity_order.get(x.get('severity', 'Medium'), 2)
        )
        
        # Use LLM to create consolidated notification
        consolidation_prompt = f"""Consolidate the following {len(notifications)} notifications into a single, comprehensive notification email:

Notifications:
{self._format_notifications_for_llm(sorted_notifs)}

Create a consolidated email that:
1. Starts with an executive summary
2. Groups issues by severity
3. Provides clear action items
4. Is well-formatted and professional
5. Includes all critical information

Format the email with appropriate sections and formatting."""

        consolidated_body = self.call_llm(consolidation_prompt)
        
        # Determine overall severity
        highest_severity = sorted_notifs[0].get('severity', 'Medium')
        
        return {
            'subject': f"[{highest_severity}] System Alert - {len(notifications)} Issues Detected",
            'body': consolidated_body,
            'severity': highest_severity,
            'notification_count': len(notifications),
            'individual_notifications': sorted_notifs
        }
    
    def _format_notifications_for_llm(self, notifications: List[Dict[str, Any]]) -> str:
        """
        Format notifications for LLM processing
        
        Args:
            notifications: List of notifications
            
        Returns:
            Formatted string
        """
        formatted = []
        
        for i, notif in enumerate(notifications, 1):
            formatted.append(f"\nNotification {i}:")
            formatted.append(f"  ID: {notif.get('id', 'N/A')}")
            formatted.append(f"  Severity: {notif.get('severity', 'Medium')}")
            formatted.append(f"  Subject: {notif.get('subject', 'N/A')}")
            formatted.append(f"  Body: {notif.get('body', '')[:300]}...")
            formatted.append(f"  Source: {notif.get('generated_by', 'Unknown')}")
        
        return '\n'.join(formatted)
    
    def _send_notifications(
        self,
        consolidated_notification: Dict[str, Any],
        recipients: List[str]
    ) -> int:
        """
        Send consolidated notification via email
        
        Args:
            consolidated_notification: Consolidated notification
            recipients: Email recipients
            
        Returns:
            Number of successfully sent emails
        """
        if not self.sendgrid_client:
            logger.warning("SendGrid not configured, simulating email send")
            self._log_notification(consolidated_notification, recipients)
            return len(recipients)
        
        sent_count = 0
        
        try:
            # Create email
            message = Mail(
                from_email=Email(config.email.from_email),
                to_emails=[To(email) for email in recipients],
                subject=consolidated_notification.get('subject', 'System Notification'),
                plain_text_content=Content("text/plain", consolidated_notification.get('body', ''))
            )
            
            # Send email
            response = self.sendgrid_client.send(message)
            
            if response.status_code >= 200 and response.status_code < 300:
                sent_count = len(recipients)
                logger.info(f"Email sent successfully to {sent_count} recipients")
            else:
                logger.error(f"Failed to send email: {response.status_code}")
        
        except Exception as e:
            logger.error(f"Error sending notification email: {e}")
            # Log notification for debugging
            self._log_notification(consolidated_notification, recipients)
        
        return sent_count
    
    def _log_notification(self, notification: Dict[str, Any], recipients: List[str]):
        """
        Log notification details (fallback when email can't be sent)
        
        Args:
            notification: Notification object
            recipients: Recipients list
        """
        logger.info("=" * 80)
        logger.info("NOTIFICATION (Email Not Sent)")
        logger.info("=" * 80)
        logger.info(f"Recipients: {', '.join(recipients)}")
        logger.info(f"Subject: {notification.get('subject', 'N/A')}")
        logger.info(f"Severity: {notification.get('severity', 'N/A')}")
        logger.info("-" * 80)
        logger.info(notification.get('body', '')[:500])
        logger.info("=" * 80)
