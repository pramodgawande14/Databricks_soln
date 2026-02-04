# Databricks AI Agent Solution - Folder Structure

## Directory Tree

```
databricks_ai_agent/
│
├── README.md                      # Comprehensive documentation
├── requirements.txt               # Python package dependencies
├── .env.template                  # Environment configuration template
├── .env                          # Actual environment variables (not in git)
├── .gitignore                    # Git ignore patterns
│
├── config.py                     # Configuration management
│                                 # - Databricks config
│                                 # - LLM config
│                                 # - Email config
│                                 # - Redis config
│                                 # - Agent-specific configs
│
├── session_manager.py            # Session Management
│                                 # - Redis-based session storage
│                                 # - In-memory fallback
│                                 # - Agent state tracking
│                                 # - Execution logging
│
├── databricks_tools.py           # Databricks Client & Tools
│                                 # - SQL query execution
│                                 # - Table operations
│                                 # - Time series analysis
│                                 # - Anomaly detection
│                                 # - Error summary
│                                 # - Statistics gathering
│
├── base_agent.py                 # Base Agent Class
│                                 # - Session initialization
│                                 # - LLM interaction (LiteLLM)
│                                 # - Databricks query execution
│                                 # - State management
│                                 # - Abstract execute method
│
├── orchestrator_agent.py         # Orchestrator Agent
│                                 # - Sequential agent execution
│                                 # - Workflow coordination
│                                 # - Data passing between agents
│                                 # - Execution summary generation
│                                 # - Error handling
│
├── monitoring_agent.py           # Monitoring Agent
│                                 # - SQL query execution
│                                 # - Data analysis using LLM
│                                 # - Health monitoring
│                                 # - Insight extraction
│                                 # - Accesses: catalog AA, schema BB
│
├── network_check_agent.py        # Network Check Agent
│                                 # - Network health analysis
│                                 # - System issue detection
│                                 # - Multi-source data correlation
│                                 # - Notification generation
│                                 # - Accesses: catalog AA/BB and TT/PP
│
├── notification_agent.py         # Notification Agent
│                                 # - Input consolidation
│                                 # - Email generation (LLM)
│                                 # - SendGrid integration
│                                 # - Delivery tracking
│
├── main.py                       # Main Application Entry Point
│                                 # - Logging setup
│                                 # - Example executions
│                                 # - Demo workflows
│
└── logs/                         # Log Files (auto-created)
    └── agent_execution.log       # Rotating log file
```

## Component Relationships

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                               │
│                   (Entry Point)                              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  orchestrator_agent.py                       │
│           (Manages Sequential Execution)                     │
└──────┬──────────────┬─────────────────┬─────────────────────┘
       │              │                 │
       │              │                 │
       ▼              ▼                 ▼
┌─────────────┐ ┌──────────────┐ ┌──────────────────┐
│ Monitoring  │ │ Network Check│ │  Notification    │
│   Agent     │ │    Agent     │ │     Agent        │
└──────┬──────┘ └──────┬───────┘ └────────┬─────────┘
       │               │                   │
       │               │                   │
       └───────┬───────┴───────────────────┘
               │
               ▼
       ┌───────────────┐
       │  base_agent   │
       │  (Base Class) │
       └───────┬───────┘
               │
       ┌───────┴────────┬──────────────┬─────────────┐
       │                │              │             │
       ▼                ▼              ▼             ▼
┌─────────────┐ ┌──────────────┐ ┌────────┐ ┌────────────┐
│  session_   │ │  databricks_ │ │ LiteLLM│ │   config   │
│  manager    │ │    tools     │ │ (GPT-4)│ │            │
└─────────────┘ └──────────────┘ └────────┘ └────────────┘
```

## Data Flow Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                    1. ORCHESTRATOR                           │
│                 (Starts Execution)                           │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│              2. MONITORING AGENT                             │
│  ┌────────────────────────────────────────┐                  │
│  │ - Execute user SQL query               │                  │
│  │ - Analyze data with LLM                │                  │
│  │ - Extract insights                     │                  │
│  │ - Monitor table health                 │                  │
│  │                                        │                  │
│  │ Data Source: Catalog AA, Schema BB     │                  │
│  └────────────────────────────────────────┘                  │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         │ [Monitoring Results]
                         ▼
┌──────────────────────────────────────────────────────────────┐
│            3. NETWORK CHECK AGENT                            │
│  ┌────────────────────────────────────────┐                  │
│  │ - Analyze network health               │                  │
│  │ - Detect system issues                 │                  │
│  │ - Correlate multi-source data          │                  │
│  │ - Generate notifications               │                  │
│  │                                        │                  │
│  │ Data Sources:                          │                  │
│  │  - Catalog AA, Schema BB               │                  │
│  │  - Catalog TT, Schema PP               │                  │
│  └────────────────────────────────────────┘                  │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         │ [Network Check Results + Notifications]
                         ▼
┌──────────────────────────────────────────────────────────────┐
│             4. NOTIFICATION AGENT                            │
│  ┌────────────────────────────────────────┐                  │
│  │ Input:                                 │                  │
│  │  - Monitoring results                  │                  │
│  │  - Network check results               │                  │
│  │  - Generated notifications             │                  │
│  │                                        │                  │
│  │ Processing:                            │                  │
│  │  - Consolidate notifications           │                  │
│  │  - Generate email content (LLM)        │                  │
│  │  - Send via SendGrid                   │                  │
│  │                                        │                  │
│  │ Output:                                │                  │
│  │  - Email to call center managers       │                  │
│  └────────────────────────────────────────┘                  │
└────────────────────────┬─────────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────┐
│                5. EXECUTION COMPLETE                         │
│             (Summary Generated)                              │
└──────────────────────────────────────────────────────────────┘
```

## Session Management Flow

```
┌─────────────┐
│   Agent     │
│  Starts     │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ Create/Get Session  │
│  (Session Manager)  │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│   Store in Redis    │
│  (or In-Memory)     │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  Agent Executes     │
│  - Updates state    │
│  - Logs actions     │
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│  Session Complete   │
│  (State Persisted)  │
└─────────────────────┘
```

## File Purposes

### Core Files
- **config.py**: Centralized configuration using Pydantic models
- **session_manager.py**: Redis-based session persistence
- **databricks_tools.py**: All Databricks data access operations

### Agent Files
- **base_agent.py**: Abstract base class with common functionality
- **orchestrator_agent.py**: Workflow orchestration
- **monitoring_agent.py**: Data monitoring and analysis
- **network_check_agent.py**: Network/system health checks
- **notification_agent.py**: Email notification delivery

### Support Files
- **main.py**: Application entry point with examples
- **requirements.txt**: Python dependencies
- **.env.template**: Configuration template
- **README.md**: Documentation

## Key Design Patterns

1. **Inheritance**: All agents inherit from `BaseAgent`
2. **Singleton**: Session manager and orchestrator use singleton pattern
3. **Strategy**: Different agents implement different analysis strategies
4. **Observer**: Session manager tracks all agent state changes
5. **Template Method**: Base agent defines execution template

## Deployment Structure

For production deployment, consider:

```
production/
├── databricks_ai_agent/          # Application code
├── config/
│   ├── .env.prod                 # Production environment
│   └── .env.staging              # Staging environment
├── scripts/
│   ├── deploy.sh                 # Deployment script
│   └── health_check.sh           # Health monitoring
├── docker/
│   ├── Dockerfile                # Container definition
│   └── docker-compose.yml        # Service orchestration
└── kubernetes/
    ├── deployment.yaml           # K8s deployment
    └── service.yaml              # K8s service
```
