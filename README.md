# Databricks AI Agent Solution

A comprehensive AI agent solution for monitoring and analyzing data in Databricks environments, with automated notification capabilities.

## Overview

This solution provides an orchestrated multi-agent system that:
- Monitors Databricks data using user-provided SQL queries
- Analyzes network and system health
- Detects anomalies and issues
- Generates and sends automated email notifications to call center location managers

## Architecture

The solution consists of the following components:

### Agents

1. **Base Agent**: Provides common functionality including:
   - Session management
   - LiteLLM integration (GPT-4)
   - Databricks query execution
   - State management

2. **Orchestrator Agent**: Manages sequential execution of agents:
   - Coordinates agent workflow
   - Passes data between agents
   - Monitors execution status
   - Provides execution summaries

3. **Monitoring Agent**: Reads and analyzes Databricks data:
   - Executes user-provided SQL queries
   - Analyzes data for patterns and trends
   - Monitors table health
   - Detects anomalies
   - Accesses catalog `AA` and schema `BB`

4. **Network Check Agent**: Analyzes network and system health:
   - Detects network connectivity issues
   - Identifies system performance problems
   - Analyzes error patterns
   - Generates location-specific notifications
   - Accesses catalog `AA`, schema `BB` and catalog `TT`, schema `PP`

5. **Notification Agent**: Consolidates and sends notifications:
   - Collects inputs from all agents
   - Consolidates notifications
   - Sends email via SendGrid
   - Tracks delivery status

### Tools

**Databricks Client** provides comprehensive data access:
- Execute SQL queries
- List tables in catalog/schema
- Describe table structure
- Get sample data with column information
- Retrieve table statistics
- Analyze time series health
- Detect anomalies
- Get error summaries

**Session Manager** handles state persistence:
- Redis-based session storage
- In-memory fallback
- Agent state tracking
- Execution logging

## Installation

### Prerequisites

- Python 3.8+
- Databricks workspace with SQL warehouse
- Redis server (optional, for session management)
- SendGrid account (for email notifications)

### Setup

1. Clone or download the project:
```bash
cd databricks_ai_agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
```bash
cp .env.template .env
# Edit .env with your configuration
```

4. Required environment variables:
```
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your_databricks_token
DATABRICKS_CLUSTER_ID=your_sql_warehouse_id
OPENAI_API_KEY=your_openai_api_key
SENDGRID_API_KEY=your_sendgrid_api_key
NOTIFICATION_FROM_EMAIL=notifications@yourcompany.com
NOTIFICATION_TO_EMAILS=manager1@company.com,manager2@company.com
```

## Usage

### Basic Usage

```python
from orchestrator_agent import orchestrator

# Configure execution
execution_config = {
    'monitoring': {
        'table_name': 'system_logs',
        'analysis_type': 'error_analysis'
    },
    'network_check': {
        'primary_table': 'network_metrics',
        'additional_table': 'call_center_status'
    },
    'notification': {
        'recipients': ['manager1@company.com']
    }
}

# Execute orchestrated workflow
results = orchestrator.execute(execution_config=execution_config)

print(f"Status: {results['status']}")
print(f"Notifications sent: {results['summary']['notifications_sent']}")
```

### Custom SQL Query

```python
execution_config = {
    'monitoring': {
        'sql_query': '''
            SELECT location, COUNT(*) as error_count
            FROM AA.BB.system_logs
            WHERE timestamp >= CURRENT_TIMESTAMP - INTERVAL 1 HOUR
            GROUP BY location
            HAVING error_count > 10
        ''',
        'analysis_type': 'location_performance'
    }
}

results = orchestrator.execute(execution_config=execution_config)
```

### Individual Agent Usage

```python
from monitoring_agent import MonitoringAgent

# Initialize agent
monitoring = MonitoringAgent()
monitoring.initialize_session()

# Monitor table health
health_results = monitoring.monitor_table_health(
    table_name='transaction_logs',
    timestamp_column='created_at',
    metric_column='transaction_count',
    lookback_hours=24
)

print(f"Health status: {health_results['status']}")
```

### Using Databricks Tools Directly

```python
from databricks_tools import databricks_client

# List tables
tables = databricks_client.list_tables('AA', 'BB')
print(f"Found {len(tables)} tables")

# Get table statistics
stats = databricks_client.get_table_statistics('AA', 'BB', 'system_logs')
print(f"Row count: {stats['row_count']}")

# Detect anomalies
anomalies = databricks_client.detect_anomalies(
    'AA', 'BB', 'metrics_table',
    metric_column='response_time',
    timestamp_column='timestamp',
    threshold_std=3.0
)

if anomalies['anomalies_found']:
    print(f"Found {anomalies['count']} anomalies")
```

## Execution Sequence

The Orchestrator Agent executes agents in the following sequence:

```
1. Monitoring Agent
   ↓ (provides data and insights)
2. Network Check Agent
   ↓ (provides network health analysis and notifications)
3. Notification Agent
   ↓ (consolidates and sends notifications)
[Complete]
```

## Features

### Session Management
- Persistent session storage using Redis
- In-memory fallback when Redis unavailable
- Execution logging and state tracking
- Session recovery and status monitoring

### LLM Integration
- LiteLLM for flexible model support
- GPT-4 by default (configurable)
- System and user prompt customization
- Automatic prompt generation for analysis

### Data Analysis
- Real-time query execution (no caching)
- Time series health analysis
- Anomaly detection using statistical methods
- Error pattern recognition
- Location-specific analysis

### Notification System
- Email notifications via SendGrid
- Notification consolidation
- Severity-based prioritization
- Professional email formatting
- Delivery tracking

## Configuration

### Monitoring Agent Configuration
```python
MONITORING_CATALOG=AA
MONITORING_SCHEMA=BB
```

### Network Check Agent Configuration
```python
NETWORK_CATALOG=AA
NETWORK_SCHEMA=BB
NETWORK_ADDITIONAL_CATALOG=TT
NETWORK_ADDITIONAL_SCHEMA=PP
```

### LLM Configuration
```python
LITELLM_MODEL=gpt-4
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=4000
```

## Logging

Logs are written to both console and file:
- Console: Colored output with timestamp
- File: Rotating log files (10 MB per file, 7 days retention)
- Location: `logs/agent_execution.log`

## Error Handling

The solution includes comprehensive error handling:
- Agent-level error recovery
- Session state preservation on failure
- Detailed error logging
- Graceful degradation

## Security Considerations

- Store API keys in environment variables
- Use `.env` file (not committed to git)
- Implement least-privilege access for Databricks tokens
- Use secure channels for email notifications
- Regularly rotate credentials

## Troubleshooting

### Redis Connection Failed
The system automatically falls back to in-memory session storage if Redis is unavailable.

### SendGrid Email Sending Failed
Check your SendGrid API key and verify from_email is configured correctly.

### Databricks Connection Issues
- Verify DATABRICKS_HOST includes `https://`
- Ensure DATABRICKS_TOKEN has appropriate permissions
- Check that SQL warehouse ID is correct

### No Data Returned
- Verify catalog and schema names are correct
- Ensure tables exist and have data
- Check Databricks permissions

## Performance Considerations

- **No Caching**: All queries execute in real-time for live data analysis
- **Query Optimization**: Write efficient SQL queries for large tables
- **Batch Processing**: Consider running orchestration on a schedule
- **Rate Limiting**: Be mindful of Databricks and API rate limits

## Extension Points

The solution can be extended by:
1. Adding new agents (inherit from `BaseAgent`)
2. Creating custom Databricks tools
3. Implementing additional notification channels
4. Adding custom analysis algorithms
5. Integrating with other data sources

## Example: Adding a Custom Agent

```python
from base_agent import BaseAgent

class CustomAgent(BaseAgent):
    def __init__(self):
        system_prompt = "Your custom agent prompt"
        super().__init__(name="CustomAgent", system_prompt=system_prompt)
    
    def execute(self, **kwargs):
        # Your agent logic here
        results = {
            'agent': self.name,
            'status': 'success',
            'data': {}
        }
        return results
```

## License

[Your License Here]

## Support

For issues and questions:
- Check the logs in `logs/agent_execution.log`
- Review configuration in `.env`
- Verify Databricks connectivity

## Contributors

[Your Name/Team]

## Version History

- v1.0.0 - Initial release
  - Orchestrator Agent
  - Monitoring Agent
  - Network Check Agent
  - Notification Agent
  - Databricks Tools
  - Session Management
