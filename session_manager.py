"""
Session Management for AI Agents
Handles state persistence and session tracking across agent executions
"""
import json
import uuid
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import redis
from loguru import logger
from config import config


class SessionManager:
    """
    Manages session state for AI agents using Redis
    """
    
    def __init__(self):
        self.redis_client = None
        self._connect()
    
    def _connect(self):
        """Connect to Redis"""
        try:
            self.redis_client = redis.Redis(
                host=config.redis.host,
                port=config.redis.port,
                db=config.redis.db,
                password=config.redis.password if config.redis.password else None,
                decode_responses=True
            )
            # Test connection
            self.redis_client.ping()
            logger.info("Connected to Redis for session management")
        except Exception as e:
            logger.warning(f"Redis connection failed, using in-memory fallback: {e}")
            self.redis_client = None
            self._memory_store = {}
    
    def create_session(self, metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Create a new session
        
        Args:
            metadata: Optional metadata for the session
            
        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        
        session_data = {
            'session_id': session_id,
            'created_at': datetime.now().isoformat(),
            'status': 'active',
            'metadata': metadata or {},
            'agent_states': {},
            'execution_log': []
        }
        
        self._save_session(session_id, session_data)
        logger.info(f"Created session: {session_id}")
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data
        
        Args:
            session_id: Session ID
            
        Returns:
            Session data or None if not found
        """
        if self.redis_client:
            try:
                data = self.redis_client.get(f"session:{session_id}")
                return json.loads(data) if data else None
            except Exception as e:
                logger.error(f"Error retrieving session {session_id}: {e}")
                return None
        else:
            return self._memory_store.get(session_id)
    
    def update_session(self, session_id: str, updates: Dict[str, Any]):
        """
        Update session data
        
        Args:
            session_id: Session ID
            updates: Dictionary of updates to apply
        """
        session = self.get_session(session_id)
        if session:
            session.update(updates)
            session['updated_at'] = datetime.now().isoformat()
            self._save_session(session_id, session)
            logger.debug(f"Updated session: {session_id}")
    
    def update_agent_state(self, session_id: str, agent_name: str, state: Dict[str, Any]):
        """
        Update state for a specific agent in the session
        
        Args:
            session_id: Session ID
            agent_name: Name of the agent
            state: Agent state data
        """
        session = self.get_session(session_id)
        if session:
            if 'agent_states' not in session:
                session['agent_states'] = {}
            
            session['agent_states'][agent_name] = {
                'state': state,
                'updated_at': datetime.now().isoformat()
            }
            
            self._save_session(session_id, session)
            logger.debug(f"Updated agent state for {agent_name} in session {session_id}")
    
    def get_agent_state(self, session_id: str, agent_name: str) -> Optional[Dict[str, Any]]:
        """
        Get state for a specific agent
        
        Args:
            session_id: Session ID
            agent_name: Name of the agent
            
        Returns:
            Agent state or None
        """
        session = self.get_session(session_id)
        if session and 'agent_states' in session:
            agent_data = session['agent_states'].get(agent_name)
            return agent_data['state'] if agent_data else None
        return None
    
    def log_execution(self, session_id: str, agent_name: str, action: str, result: Any):
        """
        Log agent execution in session
        
        Args:
            session_id: Session ID
            agent_name: Name of the agent
            action: Action performed
            result: Result of the action
        """
        session = self.get_session(session_id)
        if session:
            if 'execution_log' not in session:
                session['execution_log'] = []
            
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'agent': agent_name,
                'action': action,
                'result': str(result)[:500]  # Limit size
            }
            
            session['execution_log'].append(log_entry)
            self._save_session(session_id, session)
    
    def complete_session(self, session_id: str, final_status: str = 'completed'):
        """
        Mark session as completed
        
        Args:
            session_id: Session ID
            final_status: Final status of the session
        """
        session = self.get_session(session_id)
        if session:
            session['status'] = final_status
            session['completed_at'] = datetime.now().isoformat()
            self._save_session(session_id, session)
            logger.info(f"Session {session_id} marked as {final_status}")
    
    def _save_session(self, session_id: str, session_data: Dict[str, Any], ttl: int = 86400):
        """
        Save session data to storage
        
        Args:
            session_id: Session ID
            session_data: Session data to save
            ttl: Time to live in seconds (default 24 hours)
        """
        if self.redis_client:
            try:
                self.redis_client.setex(
                    f"session:{session_id}",
                    ttl,
                    json.dumps(session_data)
                )
            except Exception as e:
                logger.error(f"Error saving session {session_id}: {e}")
        else:
            self._memory_store[session_id] = session_data
    
    def list_active_sessions(self) -> list:
        """
        List all active sessions
        
        Returns:
            List of active session IDs
        """
        if self.redis_client:
            try:
                keys = self.redis_client.keys("session:*")
                sessions = []
                for key in keys:
                    data = self.redis_client.get(key)
                    if data:
                        session = json.loads(data)
                        if session.get('status') == 'active':
                            sessions.append(session['session_id'])
                return sessions
            except Exception as e:
                logger.error(f"Error listing sessions: {e}")
                return []
        else:
            return [
                sid for sid, data in self._memory_store.items()
                if data.get('status') == 'active'
            ]
    
    def close(self):
        """Close Redis connection"""
        if self.redis_client:
            self.redis_client.close()
            logger.info("Session manager closed")


# Singleton instance
session_manager = SessionManager()
