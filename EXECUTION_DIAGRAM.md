# Agent Execution Sequence Diagram

## Sequential Execution Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                                                                     │
│                      ORCHESTRATOR AGENT                             │
│                  (Manages Sequential Execution)                     │
│                                                                     │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ Initializes Session
                             ▼
                    ┌─────────────────┐
                    │ Session Manager │
                    │   (Redis/RAM)   │
                    └─────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│  STEP 1: MONITORING AGENT                                         │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│                                                                    │
│  Input:                                                            │
│    - User SQL Query OR Table Name                                 │
│    - Analysis Type                                                 │
│                                                                    │
│  Processing:                                                       │
│    ┌──────────────────┐                                           │
│    │ Execute Query    │ ─────┐                                    │
│    └──────────────────┘      │                                    │
│                              ▼                                     │
│    ┌──────────────────────────────┐                               │
│    │ Databricks Client (AA.BB)   │                               │
│    │  - Execute SQL               │                               │
│    │  - Get Statistics            │                               │
│    │  - Sample Data               │                               │
│    │  - Health Analysis           │                               │
│    └──────────────────────────────┘                               │
│                              │                                     │
│                              ▼                                     │
│    ┌──────────────────────────────┐                               │
│    │  Analyze with LLM (GPT-4)   │                               │
│    │  - Pattern Recognition       │                               │
│    │  - Insight Extraction        │                               │
│    │  - Anomaly Detection         │                               │
│    └──────────────────────────────┘                               │
│                                                                    │
│  Output:                                                           │
│    ✓ Data Analysis Results                                        │
│    ✓ Insights List                                                │
│    ✓ Row Count                                                    │
│    ✓ Health Metrics                                               │
│                                                                    │
└────────────────────────┬───────────────────────────────────────────┘
                         │
                         │ Monitoring Results
                         ▼
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│  STEP 2: NETWORK CHECK AGENT                                      │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│                                                                    │
│  Input:                                                            │
│    - Primary Table Name (AA.BB)                                   │
│    - Additional Table Name (TT.PP)                                │
│    - Custom Queries (Optional)                                    │
│                                                                    │
│  Processing:                                                       │
│    ┌──────────────────────────────┐                               │
│    │ Read Primary Source (AA.BB) │                               │
│    │  - Error Summary             │                               │
│    │  - Sample Data               │                               │
│    └──────────────────────────────┘                               │
│                 │                                                  │
│                 ▼                                                  │
│    ┌──────────────────────────────┐                               │
│    │ Read Additional (TT.PP)      │                               │
│    │  - Network Metrics           │                               │
│    │  - System Health             │                               │
│    └──────────────────────────────┘                               │
│                 │                                                  │
│                 ▼                                                  │
│    ┌──────────────────────────────┐                               │
│    │  Analyze with LLM (GPT-4)   │                               │
│    │  - Detect Network Issues     │                               │
│    │  - System Problems           │                               │
│    │  - Correlate Data            │                               │
│    │  - Assess Severity           │                               │
│    └──────────────────────────────┘                               │
│                 │                                                  │
│                 ▼                                                  │
│    ┌──────────────────────────────┐                               │
│    │ Generate Notifications       │                               │
│    │  - Issue Description         │                               │
│    │  - Severity Level            │                               │
│    │  - Location-Specific         │                               │
│    │  - Recommendations           │                               │
│    └──────────────────────────────┘                               │
│                                                                    │
│  Output:                                                           │
│    ✓ Issues Detected (Yes/No)                                     │
│    ✓ Notification Objects                                         │
│    ✓ Analysis Report                                              │
│    ✓ Severity Levels                                              │
│                                                                    │
└────────────────────────┬───────────────────────────────────────────┘
                         │
                         │ Network Results + Notifications
                         ▼
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│  STEP 3: NOTIFICATION AGENT                                       │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │
│                                                                    │
│  Input:                                                            │
│    - Monitoring Agent Results                                     │
│    - Network Check Agent Results                                  │
│    - Agent Sufficiency Results (Optional)                         │
│                                                                    │
│  Processing:                                                       │
│    ┌──────────────────────────────┐                               │
│    │ Collect All Notifications   │                               │
│    │  - From Monitoring Agent     │                               │
│    │  - From Network Check Agent  │                               │
│    │  - Custom Notifications      │                               │
│    └──────────────────────────────┘                               │
│                 │                                                  │
│                 ▼                                                  │
│    ┌──────────────────────────────┐                               │
│    │ Consolidate with LLM         │                               │
│    │  - Group by Severity         │                               │
│    │  - Create Summary            │                               │
│    │  - Format for Managers       │                               │
│    │  - Add Action Items          │                               │
│    └──────────────────────────────┘                               │
│                 │                                                  │
│                 ▼                                                  │
│    ┌──────────────────────────────┐                               │
│    │  Send via SendGrid           │                               │
│    │  - Email Formatting          │                               │
│    │  - Recipient Management      │                               │
│    │  - Delivery Tracking         │                               │
│    └──────────────────────────────┘                               │
│                                                                    │
│  Output:                                                           │
│    ✓ Notifications Created                                        │
│    ✓ Notifications Sent                                           │
│    ✓ Delivery Status                                              │
│    ✓ Recipient List                                               │
│                                                                    │
└────────────────────────┬───────────────────────────────────────────┘
                         │
                         │ Final Results
                         ▼
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                    ORCHESTRATOR SUMMARY                            │
│                                                                    │
│  ┌────────────────────────────────────────────────────────┐      │
│  │ Execution Summary (Generated by LLM)                   │      │
│  │                                                         │      │
│  │  • Overall Status: Success/Failed                      │      │
│  │  • Agents Executed: 3/3                                │      │
│  │  • Issues Detected: Yes/No                             │      │
│  │  • Notifications Sent: N                               │      │
│  │  • Session ID: xxx-xxx-xxx                             │      │
│  │  • Execution Time: XX seconds                          │      │
│  │                                                         │      │
│  │  Key Findings:                                         │      │
│  │    - Finding 1                                         │      │
│  │    - Finding 2                                         │      │
│  │    - Finding 3                                         │      │
│  │                                                         │      │
│  │  Recommendations:                                      │      │
│  │    - Recommendation 1                                  │      │
│  │    - Recommendation 2                                  │      │
│  └────────────────────────────────────────────────────────┘      │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘


## Data Flow

┌─────────┐
│  User   │
└────┬────┘
     │ Configuration
     ▼
┌─────────────────┐
│  Orchestrator   │
└────┬────────────┘
     │
     ├─────────────────────────────────────┐
     │                                     │
     ▼                                     ▼
┌──────────────┐                    ┌──────────────┐
│  Databricks  │                    │   LiteLLM    │
│              │                    │   (GPT-4)    │
│ Catalog AA   │                    │              │
│ Schema BB    │                    │  Analysis &  │
│              │◄───── Queries ────►│ Generation   │
│ Catalog TT   │                    │              │
│ Schema PP    │                    └──────────────┘
└──────────────┘                           │
     │                                     │
     │                                     │
     ▼                                     ▼
┌──────────────────────────────────────────────┐
│           Consolidated Results               │
└────────────────┬─────────────────────────────┘
                 │
                 ▼
           ┌──────────┐
           │ SendGrid │
           │  Email   │
           └─────┬────┘
                 │
                 ▼
        ┌────────────────┐
        │ Call Center    │
        │ Managers       │
        └────────────────┘


## Session State Management

┌──────────────────────────────────────────────────────────┐
│                   Session Timeline                       │
│                                                          │
│  Start  ──┬──► Agent 1 ──┬──► Agent 2 ──┬──► Agent 3   │
│           │              │              │               │
│           ▼              ▼              ▼               │
│        ┌──────────────────────────────────┐            │
│        │         Redis / Memory           │            │
│        │                                  │            │
│        │  Session State:                  │            │
│        │   • Agent States                 │            │
│        │   • Execution Log                │            │
│        │   • Results                      │            │
│        │   • Metadata                     │            │
│        └──────────────────────────────────┘            │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

## Component Interaction

```
┌─────────────────────────────────────────────────────────────┐
│                        LAYERS                               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Application Layer:                                         │
│    • main.py                                                │
│    • Example Scripts                                        │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Orchestration Layer:                                       │
│    • orchestrator_agent.py                                  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Agent Layer:                                               │
│    • monitoring_agent.py                                    │
│    • network_check_agent.py                                 │
│    • notification_agent.py                                  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Base Services Layer:                                       │
│    • base_agent.py (LLM Integration)                        │
│    • session_manager.py (State Management)                  │
│    • databricks_tools.py (Data Access)                      │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Infrastructure Layer:                                      │
│    • Databricks (Data Source)                               │
│    • LiteLLM/OpenAI (AI Models)                             │
│    • Redis (Session Storage)                                │
│    • SendGrid (Email Delivery)                              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```
