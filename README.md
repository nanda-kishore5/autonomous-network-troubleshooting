
# Autonomous AI Network Troubleshooting & Root Cause Analysis

An evidence-based multi-agent Python application for telecom network incident analysis, root-cause investigation, network correlation, and runbook-based remediation recommendations.

## 1. Project Overview

Telecom networks contain multiple interconnected components, including:

- 5G Radio Access Network (RAN)
- 5G Core
- Fiber Backhaul
- Transport Routers
- RAN Aggregation

When network failures occur, engineers must investigate alarms, KPI telemetry, equipment logs, and network topology to identify the likely source of the problem.

This project automates much of that investigation through a coordinated multi-agent workflow.

The application analyzes synthetic telecom incident data, ranks possible root causes, independently checks supporting evidence, detects recommendation conflicts, and retrieves relevant troubleshooting runbooks.

**Important:** The application generates recommendations only. It does not execute network configuration changes.

## 2. Key Features

- Multi-agent network troubleshooting.
- Network alarm analysis and severity assessment.
- KPI anomaly detection.
- Equipment log analysis.
- Temporal and topology-based alarm correlation.
- Evidence-based root-cause ranking.
- Independent evidence inspection.
- Bounded self-correction and validation.
- Runbook-based remediation recommendations.
- Interactive Streamlit dashboard.
- Automated testing using pytest.
- Human approval required before remediation.

## 3. System Architecture

The application follows a modular multi-agent architecture.

```text
              TELECOM INCIDENT
                     |
                     v
              DATA LOADER
                     |
          +----------+----------+
          |          |           |
          v          v           v
       ALARM      NETWORK      ROOT CAUSE
      ANALYSIS   CORRELATION  INVESTIGATOR
       AGENT       AGENT        AGENT
          |          |           |
          +----------+-----------+
                     |
                     v
             MULTI-AGENT
             ORCHESTRATOR
                     |
                     v
           INDEPENDENT EVIDENCE
              VALIDATION
                     |
              +------+------+
              |             |
              v             v
          SELF-CORRECTION   VALIDATION
              |             |
              +------+------+
                     |
                     v
             REMEDIATION
               ADVISOR
                     |
                     v
              RUNBOOK MATCH
                     |
                     v
             INVESTIGATION
                 REPORT
                     |
                     v
              STREAMLIT UI
                     |
                     v
             HUMAN ENGINEER
                REVIEW
```

## 4. Multi-Agent Components

### Agent 1: Alarm Analysis Agent

File: `agents/alarm_analysis_agent.py`

Responsibilities:

- Analyze network alarms.
- Identify affected network components.
- Summarize alarm severity.
- Detect KPI anomalies.
- Build an incident alarm timeline.

### Agent 2: Network Correlation Agent

File: `agents/network_correlation_agent.py`

Responsibilities:

- Correlate alarms by time.
- Inspect network topology relationships.
- Identify connected alarm pairs.
- Assess potential shared failure domains.

Topology and temporal correlation provide investigative evidence, not definitive proof of causation.

### Agent 3: Root Cause Investigator

File: `agents/root_cause_investigator.py`

Responsibilities:

- Inspect equipment logs.
- Analyze KPI degradation.
- Evaluate alarm sequences.
- Consider historical incidents.
- Rank potential root causes using evidence scores.

Evidence scores are heuristic ranking values, not statistical probabilities.

### Agent 4: Multi-Agent Orchestrator

File: `agents/orchestrator.py`

Responsibilities:

- Coordinate the three investigation agents.
- Validate agent outputs.
- Inspect independent evidence.
- Detect conflicting root-cause recommendations.
- Apply bounded rule-based self-correction.
- Generate a consolidated investigation report.
- Integrate remediation recommendations.

### Agent 5: Remediation Advisor

File: `agents/remediation_advisor.py`

Responsibilities:

- Match the recommended root cause to a troubleshooting runbook.
- Retrieve supporting indicators.
- Provide recommended engineering actions.
- Require human approval.
- Prevent automatic remediation execution.

## 5. Synthetic Telecom Dataset

The project contains five synthetic network incidents.

| Incident | Scenario | Expected Root Cause |
|---|---|---|
| INC-1024 | Fiber backhaul degradation | Fiber Backhaul |
| INC-1025 | RAN capacity overload | 5G RAN |
| INC-1026 | 5G Core session failures | 5G Core |
| INC-1027 | Transport packet loss | Transport Router |
| INC-1028 | Site power instability | RAN Aggregation |

### Dataset Sources

| Dataset | File |
|---|---|
| Network alarms | `data/alarms/network_alarms.csv` |
| KPI telemetry | `data/kpis/kpi_telemetry.csv` |
| Equipment logs | `data/logs/equipment_logs.csv` |
| Network topology | `data/topology/network_topology.json` |
| Incident history | `data/history/incident_history.csv` |
| Incident catalog | `data/history/incident_catalog.csv` |
| Troubleshooting runbooks | `data/runbooks/troubleshooting_runbooks.json` |

## 6. Remediation Runbooks

| Runbook | Component | Condition |
|---|---|---|
| RB-001 | Fiber Backhaul | Optical signal degradation |
| RB-002 | 5G RAN | Radio resource congestion |
| RB-003 | 5G Core | AMF resource exhaustion |
| RB-004 | Transport Router | Router interface errors |
| RB-005 | RAN Aggregation | Power supply instability |

The advisor retrieves the corresponding engineering actions from the runbook dataset.

No network configuration changes are executed automatically.

## 7. Technology Stack

- Python
- Pandas
- NumPy
- Streamlit
- Pytest
- JSON
- CSV
- Network topology analysis

## 8. Project Structure

```text
autonomous-network-troubleshooting/
│
├── agents/
│   ├── __init__.py
│   ├── alarm_analysis_agent.py
│   ├── network_correlation_agent.py
│   ├── root_cause_investigator.py
│   ├── orchestrator.py
│   └── remediation_advisor.py
│
├── core/
│   ├── __init__.py
│   └── data_loader.py
│
├── data/
│   ├── alarms/
│   ├── kpis/
│   ├── logs/
│   ├── topology/
│   ├── history/
│   ├── runbooks/
│   └── generate_datasets.py
│
├── interface/
│   └── __init__.py
│
├── config/
│   └── __init__.py
│
├── tests/
│   ├── __init__.py
│   └── test_network_troubleshooting.py
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 9. Installation and Setup

### Prerequisites

- Python 3.14 or compatible Python version.
- Visual Studio Code.
- PowerShell or another terminal.

### Step 1: Open the project directory

```powershell
cd C:\Users\nanda\autonomous-network-troubleshooting
```

### Step 2: Create a virtual environment

```powershell
py -3.14 -m venv .venv
```

### Step 3: Activate the environment

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 5: Generate synthetic datasets

```powershell
python data/generate_datasets.py
```

## 10. Running the Application

### Launch the Streamlit dashboard

```powershell
streamlit run app.py
```

Select a network incident from the sidebar and click:

**Run AI Investigation**

The dashboard displays:

1. Network alarms.
2. KPI telemetry.
3. Equipment logs.
4. Root-cause assessment.
5. Self-correction results.
6. Alarm analysis.
7. Network correlation.
8. Independent evidence assessment.
9. Investigation validation.
10. Remediation recommendations.
11. Remediation safety controls.

### Run individual agents

Alarm Analysis:

```powershell
python -m agents.alarm_analysis_agent
```

Network Correlation:

```powershell
python -m agents.network_correlation_agent
```

Root Cause Investigation:

```powershell
python -m agents.root_cause_investigator
```

Remediation Advisor:

```powershell
python -m agents.remediation_advisor
```

Multi-Agent Orchestrator:

```powershell
python -m agents.orchestrator
```

## 11. Automated Testing

The project uses pytest to validate its investigation workflow.

Run the complete test suite:

```powershell
pytest -v
```

Current verified test results:

**31 tests passed.**

Test coverage includes:

- Incident data loading.
- Alarm analysis.
- Network correlation.
- Root-cause investigation.
- Remediation runbook selection.
- End-to-end orchestration.
- Self-correction.
- Human approval requirements.
- Automatic remediation safety controls.

## 12. Safety and Operational Considerations

This is a synthetic-data demonstration and not a production network management platform.

Important limitations:

- Root-cause scores are heuristic values.
- Evidence agreement is qualitative.
- Network correlation does not establish causality.
- Self-correction uses deterministic evidence rules, not an LLM.
- Historical and synthetic datasets may not represent actual network behavior.
- Remediation actions are recommendations only.
- Human approval is required before operational changes.

Production deployment would require integration with authorized network monitoring systems, real-time telemetry, access controls, audit logging, operational validation, and change-management processes.

## 13. Future Enhancements

Potential extensions include:

- Integration with real-time network monitoring platforms.
- Streaming KPI ingestion.
- LLM-assisted incident investigation.
- Retrieval-Augmented Generation (RAG) for network documentation.
- Graph-based topology reasoning.
- Historical incident learning.
- Role-based engineer approval workflows.
- Integration with network orchestration platforms.
- Observability and investigation audit trails.

## 14. Project Outcome

The application demonstrates how coordinated Python agents can analyze synthetic telecom network incidents, correlate network evidence, rank likely root causes, validate recommendations, and retrieve relevant troubleshooting procedures.

The system provides an interactive investigation workflow while retaining human control over remediation decisions.

---

**Project:** Autonomous AI Network Troubleshooting & Root Cause Analysis  
**Implementation:** Python-based multi-agent architecture  
**Interface:** Streamlit  
**Testing:** Pytest  
**Operational Safety:** Human approval required
