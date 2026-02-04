"""
Base Agent Class with LiteLLM Integration
Provides common functionality for all agents
"""
import json
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from litellm import completion
from loguru import logger
from config import config
from session_manager import session_manager
from databricks_tools import databricks_client


class BaseAgent(ABC):
    """
    Base class for all AI agents
    Provides session management, LLM interaction, and tool execution
    """
    
    def __init__(self, name: str, system_prompt: str):
        """
        Initialize base agent
        
        Args:
            name: Agent name
            system_prompt: System prompt for the agent
        """
        self.name = name
        self.system_prompt = system_prompt
        self.session_id = None
        self.tools = []
        self._register_tools()
    
    def _register_tools(self):
        """Register tools available to this agent. Override in subclasses."""
        pass
    
    def initialize_session(self, session_id: Optional[str] = None, metadata: Optional[Dict] = None) -> str:
        """
        Initialize or use existing session
        
        Args:
            session_id: Existing session ID or None to create new
            metadata: Optional session metadata
            
        Returns:
            Session ID
        """
        if session_id:
            self.session_id = session_id
            logger.info(f"Agent {self.name} using existing session: {session_id}")
        else:
            self.session_id = session_manager.create_session(metadata)
            logger.info(f"Agent {self.name} created new session: {self.session_id}")
        
        # Initialize agent state
        session_manager.update_agent_state(
            self.session_id,
            self.name,
            {'status': 'initialized', 'created_at': str(session_manager.get_session(self.session_id)['created_at'])}
        )
        
        return self.session_id
    
    def call_llm(
        self,
        user_prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = None,
        max_tokens: int = None
    ) -> str:
        """
        Call LiteLLM with prompts
        
        Args:
            user_prompt: User prompt
            system_prompt: Optional system prompt override
            temperature: Optional temperature override
            max_tokens: Optional max tokens override
            
        Returns:
            LLM response text
        """
        messages = []
        
        # Add system prompt
        if system_prompt or self.system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt or self.system_prompt
            })
        
        # Add user prompt
        messages.append({
            "role": "user",
            "content": user_prompt
        })
        
        try:
            response = completion(
                model=config.llm.model,
                messages=messages,
                temperature=temperature or config.llm.temperature,
                max_tokens=max_tokens or config.llm.max_tokens,
                api_key=config.llm.api_key
            )
            
            result = response.choices[0].message.content
            
            # Log execution
            if self.session_id:
                session_manager.log_execution(
                    self.session_id,
                    self.name,
                    'llm_call',
                    f"Prompt length: {len(user_prompt)}, Response length: {len(result)}"
                )
            
            return result
        
        except Exception as e:
            logger.error(f"LLM call failed for agent {self.name}: {e}")
            raise
    
    def execute_databricks_query(self, query: str) -> Any:
        """
        Execute Databricks query using the client
        
        Args:
            query: SQL query to execute
            
        Returns:
            Query results
        """
        try:
            result = databricks_client.execute_query(query)
            
            # Log execution
            if self.session_id:
                session_manager.log_execution(
                    self.session_id,
                    self.name,
                    'databricks_query',
                    f"Executed query, returned {len(result) if result is not None else 0} rows"
                )
            
            return result
        
        except Exception as e:
            logger.error(f"Databricks query failed for agent {self.name}: {e}")
            raise
    
    def update_state(self, state_updates: Dict[str, Any]):
        """
        Update agent state in session
        
        Args:
            state_updates: State updates to apply
        """
        if self.session_id:
            current_state = session_manager.get_agent_state(self.session_id, self.name) or {}
            current_state.update(state_updates)
            session_manager.update_agent_state(self.session_id, self.name, current_state)
    
    def get_state(self) -> Optional[Dict[str, Any]]:
        """
        Get current agent state
        
        Returns:
            Current state or None
        """
        if self.session_id:
            return session_manager.get_agent_state(self.session_id, self.name)
        return None
    
    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute agent logic. Must be implemented by subclasses.
        
        Args:
            **kwargs: Agent-specific parameters
            
        Returns:
            Execution results
        """
        pass
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """
        Get summary of agent execution
        
        Returns:
            Execution summary
        """
        state = self.get_state()
        return {
            'agent_name': self.name,
            'session_id': self.session_id,
            'state': state,
            'status': state.get('status') if state else 'unknown'
        }
