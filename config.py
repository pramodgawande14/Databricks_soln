"""
Configuration management for Databricks AI Agent solution
"""
import os
from pathlib import Path
from typing import List
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class DatabricksConfig(BaseModel):
    """Databricks connection configuration"""
    host: str = Field(default_factory=lambda: os.getenv("DATABRICKS_HOST", ""))
    token: str = Field(default_factory=lambda: os.getenv("DATABRICKS_TOKEN", ""))
    cluster_id: str = Field(default_factory=lambda: os.getenv("DATABRICKS_CLUSTER_ID", ""))


class LLMConfig(BaseModel):
    """LLM configuration"""
    api_key: str = Field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    model: str = Field(default_factory=lambda: os.getenv("LITELLM_MODEL", "gpt-4"))
    temperature: float = 0.7
    max_tokens: int = 4000


class EmailConfig(BaseModel):
    """Email notification configuration"""
    sendgrid_api_key: str = Field(default_factory=lambda: os.getenv("SENDGRID_API_KEY", ""))
    from_email: str = Field(default_factory=lambda: os.getenv("NOTIFICATION_FROM_EMAIL", ""))
    to_emails: List[str] = Field(default_factory=lambda: os.getenv("NOTIFICATION_TO_EMAILS", "").split(","))


class RedisConfig(BaseModel):
    """Redis session management configuration"""
    host: str = Field(default_factory=lambda: os.getenv("REDIS_HOST", "localhost"))
    port: int = Field(default_factory=lambda: int(os.getenv("REDIS_PORT", "6379")))
    db: int = Field(default_factory=lambda: int(os.getenv("REDIS_DB", "0")))
    password: str = Field(default_factory=lambda: os.getenv("REDIS_PASSWORD", ""))


class MonitoringConfig(BaseModel):
    """Monitoring agent configuration"""
    catalog: str = Field(default_factory=lambda: os.getenv("MONITORING_CATALOG", "AA"))
    schema: str = Field(default_factory=lambda: os.getenv("MONITORING_SCHEMA", "BB"))


class NetworkCheckConfig(BaseModel):
    """Network check agent configuration"""
    catalog: str = Field(default_factory=lambda: os.getenv("NETWORK_CATALOG", "AA"))
    schema: str = Field(default_factory=lambda: os.getenv("NETWORK_SCHEMA", "BB"))
    additional_catalog: str = Field(default_factory=lambda: os.getenv("NETWORK_ADDITIONAL_CATALOG", "TT"))
    additional_schema: str = Field(default_factory=lambda: os.getenv("NETWORK_ADDITIONAL_SCHEMA", "PP"))


class LoggingConfig(BaseModel):
    """Logging configuration"""
    level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    log_file: str = Field(default_factory=lambda: os.getenv("LOG_FILE", "logs/agent_execution.log"))


class Config(BaseModel):
    """Main configuration class"""
    databricks: DatabricksConfig = Field(default_factory=DatabricksConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    email: EmailConfig = Field(default_factory=EmailConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    network_check: NetworkCheckConfig = Field(default_factory=NetworkCheckConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)


# Global config instance
config = Config()
