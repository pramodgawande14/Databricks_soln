"""
Databricks AI Agent Solution
A comprehensive multi-agent system for monitoring and analyzing Databricks data
"""

__version__ = "1.0.0"
__author__ = "Your Team"

# Import main components for easy access
from .orchestrator_agent import orchestrator
from .monitoring_agent import MonitoringAgent
from .network_check_agent import NetworkCheckAgent
from .notification_agent import NotificationAgent
from .databricks_tools import databricks_client
from .session_manager import session_manager
from .config import config

__all__ = [
    'orchestrator',
    'MonitoringAgent',
    'NetworkCheckAgent',
    'NotificationAgent',
    'databricks_client',
    'session_manager',
    'config'
]
