# Quick Start Guide

## 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Copy template
cp .env.template .env

# Edit .env with your credentials
nano .env  # or use your preferred editor
```

Minimum required configuration:
```bash
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=dapi1234567890abcdef
DATABRICKS_CLUSTER_ID=1234-567890-abc123
OPENAI_API_KEY=sk-proj-...
```

### 3. Test Connection
```python
python -c "from databricks_tools import databricks_client; print('Connected!')"
```

### 4. Run First Example
```python
from orchestrator_agent import orchestrator

# Simple monitoring
results = orchestrator.execute(execution_config={
    'monitoring': {
        'sql_query': 'SELECT COUNT(*) as cnt FROM your_catalog.your_schema.your_table',
        'analysis_type': 'general'
    }
})

print(f"Status: {results['status']}")
```

## Common Use Cases

### Use Case 1: Monitor Table Health

```python
from monitoring_agent import MonitoringAgent

agent = MonitoringAgent()
agent.initialize_session()

results = agent.monitor_table_health(
    table_name='transaction_logs',
    timestamp_column='created_at',
    metric_column='transaction_amount',
    lookback_hours=24
)

print(f"Health Status: {results['status']}")
```

### Use Case 2: Check for Network Issues

```python
from network_check_agent import NetworkCheckAgent

agent = NetworkCheckAgent()
agent.initialize_session()

results = agent.execute(
    primary_table='system_metrics',
    additional_table='network_logs'
)

if results['issues_detected']:
    print(f"Found {len(results['notifications'])} issues")
```

### Use Case 3: Full Orchestrated Run

```python
from orchestrator_agent import orchestrator

config = {
    'monitoring': {
        'table_name': 'error_logs',
        'analysis_type': 'error_analysis'
    },
    'network_check': {
        'primary_table': 'network_status',
        'additional_table': 'call_logs'
    },
    'notification': {
        'recipients': ['team@company.com']
    }
}

results = orchestrator.execute(execution_config=config)
print(results['summary']['summary_text'])
```

## Troubleshooting

### Issue: "Redis connection failed"
**Solution**: This is normal if Redis is not installed. The system uses in-memory fallback.

### Issue: "Databricks authentication failed"
**Solution**: Check that:
- DATABRICKS_HOST includes `https://`
- DATABRICKS_TOKEN is valid
- You have permission to access the tables

### Issue: "Table not found"
**Solution**: Verify catalog, schema, and table names are correct:
```python
from databricks_tools import databricks_client
tables = databricks_client.list_tables('AA', 'BB')
print(tables)
```

### Issue: "Email not sent"
**Solution**: Check SendGrid configuration:
- SENDGRID_API_KEY is set
- NOTIFICATION_FROM_EMAIL is verified in SendGrid
- Recipients are valid email addresses

## Next Steps

1. Review [README.md](README.md) for detailed documentation
2. Check [FOLDER_STRUCTURE.md](FOLDER_STRUCTURE.md) to understand the architecture
3. Customize agents for your specific use case
4. Set up scheduled execution (cron, Airflow, etc.)
5. Add monitoring and alerting

## Example Cron Schedule

Run every hour:
```bash
0 * * * * cd /path/to/databricks_ai_agent && /usr/bin/python3 main.py >> /var/log/agents.log 2>&1
```

## Support

For issues:
1. Check logs in `logs/agent_execution.log`
2. Verify configuration in `.env`
3. Test individual components separately
4. Review error messages carefully
