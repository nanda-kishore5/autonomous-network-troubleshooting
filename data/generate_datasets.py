
import csv
import json
from pathlib import Path
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).resolve().parent

# --------------------------------------------------
# 1. DIRECTORY SETUP
# --------------------------------------------------

DIRECTORIES = [
    "alarms",
    "kpis",
    "logs",
    "topology",
    "history",
    "runbooks",
]

for directory in DIRECTORIES:
    (BASE_DIR / directory).mkdir(parents=True, exist_ok=True)


def write_csv(folder, filename, rows):
    if not rows:
        return

    path = BASE_DIR / folder / filename

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Created: {path.relative_to(BASE_DIR.parent)}")


def write_json(folder, filename, data):
    path = BASE_DIR / folder / filename

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print(f"Created: {path.relative_to(BASE_DIR.parent)}")


# --------------------------------------------------
# 2. INCIDENT DEFINITIONS
# --------------------------------------------------

INCIDENTS = [
    {
        "incident_id": "INC-1024",
        "scenario": "Fiber backhaul degradation",
        "root_component": "Fiber Backhaul",
        "root_cause": "Fiber optical signal degradation",
        "severity": "Critical",
        "sites": [f"SITE-{i:03d}" for i in range(1, 13)],
        "subscriber_impact": 8500,
        "base_time": datetime(2026, 12, 20, 9, 0),
    },
    {
        "incident_id": "INC-1025",
        "scenario": "RAN capacity overload",
        "root_component": "5G RAN",
        "root_cause": "Radio resource utilization overload",
        "severity": "High",
        "sites": ["SITE-013"],
        "subscriber_impact": 1200,
        "base_time": datetime(2026, 12, 20, 10, 0),
    },
    {
        "incident_id": "INC-1026",
        "scenario": "5G Core session failures",
        "root_component": "5G Core",
        "root_cause": "AMF service resource exhaustion",
        "severity": "Critical",
        "sites": [f"SITE-{i:03d}" for i in range(1, 7)],
        "subscriber_impact": 4200,
        "base_time": datetime(2026, 12, 20, 11, 0),
    },
    {
        "incident_id": "INC-1027",
        "scenario": "Transport packet loss",
        "root_component": "Transport Router",
        "root_cause": "Router interface errors",
        "severity": "High",
        "sites": ["SITE-007", "SITE-008"],
        "subscriber_impact": 1800,
        "base_time": datetime(2026, 12, 20, 12, 0),
    },
    {
        "incident_id": "INC-1028",
        "scenario": "Site power instability",
        "root_component": "RAN Aggregation",
        "root_cause": "Site power supply instability",
        "severity": "Medium",
        "sites": ["SITE-009"],
        "subscriber_impact": 450,
        "base_time": datetime(2026, 12, 20, 13, 0),
    },
]


# --------------------------------------------------
# 3. ALARM DATASET
# --------------------------------------------------

alarms = []

ALARM_PATTERNS = {
    "INC-1024": [
        ("Fiber Backhaul", "Optical signal degradation", "Critical", 0),
        ("Transport Router", "Packet loss detected", "Critical", 5),
        ("5G RAN", "High latency", "High", 10),
        ("5G Core", "Session establishment failures", "Critical", 15),
        ("Customer Experience", "Slow data speeds", "High", 20),
    ],
    "INC-1025": [
        ("5G RAN", "High PRB utilization", "High", 0),
        ("5G RAN", "Radio resource congestion", "High", 5),
        ("Customer Experience", "Slow data speeds", "Medium", 10),
    ],
    "INC-1026": [
        ("5G Core", "AMF CPU utilization critical", "Critical", 0),
        ("5G Core", "Session establishment failures", "Critical", 5),
        ("5G RAN", "Registration retries elevated", "High", 10),
        ("Customer Experience", "Service access failures", "High", 15),
    ],
    "INC-1027": [
        ("Transport Router", "Interface CRC errors", "High", 0),
        ("Transport Router", "Packet loss detected", "High", 5),
        ("5G RAN", "Latency threshold exceeded", "High", 10),
    ],
    "INC-1028": [
        ("RAN Aggregation", "Power supply voltage fluctuation", "Medium", 0),
        ("5G RAN", "Site availability degraded", "Medium", 5),
    ],
}

for incident in INCIDENTS:
    incident_id = incident["incident_id"]
    base_time = incident["base_time"]

    for component, alarm_name, severity, offset in ALARM_PATTERNS[incident_id]:
        alarms.append({
            "incident_id": incident_id,
            "alarm_id": f"ALM-{len(alarms) + 1:04d}",
            "timestamp": (
                base_time + timedelta(minutes=offset)
            ).isoformat(),
            "component": component,
            "alarm_name": alarm_name,
            "severity": severity,
            "status": "Active",
            "affected_sites": ",".join(incident["sites"]),
        })

write_csv("alarms", "network_alarms.csv", alarms)


# --------------------------------------------------
# 4. KPI TELEMETRY DATASET
# --------------------------------------------------

kpis = []

for incident in INCIDENTS:
    incident_id = incident["incident_id"]
    base_time = incident["base_time"]
    root = incident["root_component"]

    for step in range(6):
        timestamp = (
            base_time + timedelta(minutes=step * 5)
        ).isoformat()

        if incident_id == "INC-1024":
            values = {
                "Fiber Backhaul": (98 - step * 8, 0.1 + step * 1.1, 99.9),
                "Transport Router": (10 + step * 12, 0.1 + step * 1.0, 99.9),
                "5G RAN": (20 + step * 15, 10 + step * 12, 99.9),
                "5G Core": (35 + step * 10, 5 + step * 8, 99.9),
            }

        elif incident_id == "INC-1025":
            values = {
                "5G RAN": (70 + step * 5, 15 + step * 10, 99.8),
                "Fiber Backhaul": (96, 0.2, 99.9),
                "Transport Router": (25, 0.2, 99.9),
            }

        elif incident_id == "INC-1026":
            values = {
                "5G Core": (65 + step * 6, 5 + step * 10, 99.9),
                "Transport Router": (25, 0.2, 99.9),
                "Fiber Backhaul": (96, 0.1, 99.9),
                "5G RAN": (30 + step * 5, 5 + step * 5, 99.9),
            }

        elif incident_id == "INC-1027":
            values = {
                "Transport Router": (20 + step * 12, 0.2 + step * 1.3, 99.9),
                "Fiber Backhaul": (97, 0.1, 99.9),
                "5G RAN": (30 + step * 8, 5 + step * 6, 99.9),
            }

        else:
            values = {
                "RAN Aggregation": (40 + step * 5, 0.1, 99.9 - step * 5),
                "5G RAN": (25, 5, 99.9 - step * 8),
                "Fiber Backhaul": (97, 0.1, 99.9),
                "Transport Router": (20, 0.1, 99.9),
            }

        for component, (latency, packet_loss, availability) in values.items():
            kpis.append({
                "incident_id": incident_id,
                "timestamp": timestamp,
                "component": component,
                "latency_ms": round(latency, 2),
                "packet_loss_pct": round(packet_loss, 2),
                "availability_pct": round(availability, 2),
                "cpu_utilization_pct": (
                    min(99, 35 + step * 10)
                    if component == root else 35 + step * 2
                ),
                "optical_power_dbm": (
                    round(-4 - step * 1.2, 2)
                    if component == "Fiber Backhaul"
                    and incident_id == "INC-1024"
                    else -4.0
                ),
            })

write_csv("kpis", "kpi_telemetry.csv", kpis)


# --------------------------------------------------
# 5. EQUIPMENT LOG DATASET
# --------------------------------------------------

logs = []

LOG_MESSAGES = {
    "INC-1024": [
        ("Fiber Backhaul", "WARNING", "Optical receive power declining"),
        ("Fiber Backhaul", "ERROR", "Optical signal below recommended threshold"),
        ("Transport Router", "ERROR", "Interface packet drops increasing"),
        ("5G RAN", "WARNING", "Elevated radio access latency"),
        ("5G Core", "ERROR", "Session establishment timeout"),
    ],
    "INC-1025": [
        ("5G RAN", "WARNING", "PRB utilization approaching capacity"),
        ("5G RAN", "ERROR", "Radio scheduling congestion detected"),
    ],
    "INC-1026": [
        ("5G Core", "WARNING", "AMF CPU utilization increasing"),
        ("5G Core", "ERROR", "AMF worker pool exhausted"),
        ("5G Core", "ERROR", "Session request processing timeout"),
    ],
    "INC-1027": [
        ("Transport Router", "WARNING", "Interface error counter increasing"),
        ("Transport Router", "ERROR", "CRC errors detected on uplink"),
        ("Transport Router", "ERROR", "Packet forwarding drops detected"),
    ],
    "INC-1028": [
        ("RAN Aggregation", "WARNING", "Input voltage fluctuation detected"),
        ("RAN Aggregation", "ERROR", "Power supply instability detected"),
    ],
}

for incident in INCIDENTS:
    incident_id = incident["incident_id"]

    for component, level, message in LOG_MESSAGES[incident_id]:
        logs.append({
            "incident_id": incident_id,
            "timestamp": incident["base_time"].isoformat(),
            "component": component,
            "log_level": level,
            "message": message,
            "source": f"{component.replace(' ', '_')}_SYSLOG",
        })

write_csv("logs", "equipment_logs.csv", logs)


# --------------------------------------------------
# 6. NETWORK TOPOLOGY
# --------------------------------------------------

topology = {
    "network": "Synthetic 5G Telecom Network",
    "description": "Hierarchical network topology for RCA investigation",
    "nodes": [
        {
            "id": "CORE-001",
            "name": "5G Core",
            "type": "5G Core",
        },
        {
            "id": "RTR-001",
            "name": "Transport Router",
            "type": "Transport Router",
        },
        {
            "id": "FBR-001",
            "name": "Fiber Backhaul Segment",
            "type": "Fiber Backhaul",
        },
        {
            "id": "RAN-AGG-001",
            "name": "RAN Aggregation",
            "type": "RAN Aggregation",
        },
    ] + [
        {
            "id": f"SITE-{i:03d}",
            "name": f"Radio Site {i:03d}",
            "type": "5G RAN Site",
        }
        for i in range(1, 14)
    ],
    "links": [
        {"source": "CORE-001", "target": "RTR-001"},
        {"source": "RTR-001", "target": "FBR-001"},
        {"source": "FBR-001", "target": "RAN-AGG-001"},
    ] + [
        {
            "source": "RAN-AGG-001",
            "target": f"SITE-{i:03d}",
        }
        for i in range(1, 14)
    ],
}

write_json("topology", "network_topology.json", topology)


# --------------------------------------------------
# 7. HISTORICAL INCIDENT DATASET
# --------------------------------------------------

history = [
    {
        "incident_id": "HIST-001",
        "component": "Fiber Backhaul",
        "root_cause": "Fiber connector degradation",
        "symptoms": "Packet loss, RAN latency, session failures",
        "resolution": "Fiber connector inspection and cleaning",
        "resolution_status": "Resolved",
    },
    {
        "incident_id": "HIST-002",
        "component": "5G RAN",
        "root_cause": "Radio resource congestion",
        "symptoms": "High PRB utilization and slow speeds",
        "resolution": "Capacity optimization",
        "resolution_status": "Resolved",
    },
    {
        "incident_id": "HIST-003",
        "component": "5G Core",
        "root_cause": "AMF resource exhaustion",
        "symptoms": "Session establishment failures",
        "resolution": "Service resource investigation",
        "resolution_status": "Resolved",
    },
    {
        "incident_id": "HIST-004",
        "component": "Transport Router",
        "root_cause": "Router interface errors",
        "symptoms": "CRC errors and packet loss",
        "resolution": "Interface inspection",
        "resolution_status": "Resolved",
    },
    {
        "incident_id": "HIST-005",
        "component": "RAN Aggregation",
        "root_cause": "Power supply instability",
        "symptoms": "Site availability degradation",
        "resolution": "Power supply inspection",
        "resolution_status": "Resolved",
    },
]

write_csv("history", "incident_history.csv", history)


# --------------------------------------------------
# 8. TROUBLESHOOTING RUNBOOKS
# --------------------------------------------------

runbooks = [
    {
        "runbook_id": "RB-001",
        "component": "Fiber Backhaul",
        "condition": "Optical signal degradation",
        "indicators": [
            "Optical receive power declining",
            "Optical power below threshold",
            "Transport packet loss following optical degradation",
        ],
        "recommended_actions": [
            "Inspect the affected fiber segment",
            "Verify optical transmit and receive power levels",
            "Inspect fiber connectors and splices",
            "Escalate to the fiber maintenance team",
        ],
        "requires_human_approval": True,
    },
    {
        "runbook_id": "RB-002",
        "component": "5G RAN",
        "condition": "Radio resource congestion",
        "indicators": [
            "High PRB utilization",
            "Radio scheduling congestion",
        ],
        "recommended_actions": [
            "Review cell utilization",
            "Evaluate capacity expansion",
            "Review load balancing opportunities",
        ],
        "requires_human_approval": True,
    },
    {
        "runbook_id": "RB-003",
        "component": "5G Core",
        "condition": "AMF resource exhaustion",
        "indicators": [
            "AMF CPU utilization increasing",
            "AMF worker pool exhausted",
            "Session processing timeout",
        ],
        "recommended_actions": [
            "Inspect AMF resource utilization",
            "Review service logs",
            "Evaluate resource scaling",
        ],
        "requires_human_approval": True,
    },
    {
        "runbook_id": "RB-004",
        "component": "Transport Router",
        "condition": "Router interface errors",
        "indicators": [
            "CRC errors",
            "Packet forwarding drops",
            "Increasing interface error counters",
        ],
        "recommended_actions": [
            "Inspect router interface counters",
            "Check interface health",
            "Review transport path configuration",
        ],
        "requires_human_approval": True,
    },
    {
        "runbook_id": "RB-005",
        "component": "RAN Aggregation",
        "condition": "Power supply instability",
        "indicators": [
            "Input voltage fluctuation",
            "Power supply instability",
        ],
        "recommended_actions": [
            "Inspect power supply readings",
            "Verify power connections",
            "Escalate to site maintenance",
        ],
        "requires_human_approval": True,
    },
]

write_json("runbooks", "troubleshooting_runbooks.json", runbooks)


# --------------------------------------------------
# 9. INCIDENT CATALOG
# --------------------------------------------------

catalog = []

for incident in INCIDENTS:
    catalog.append({
        "incident_id": incident["incident_id"],
        "scenario": incident["scenario"],
        "severity": incident["severity"],
        "affected_sites": len(incident["sites"]),
        "subscriber_impact": incident["subscriber_impact"],
        "status": "Open",
    })

write_csv("history", "incident_catalog.csv", catalog)


# --------------------------------------------------
# 10. GENERATION SUMMARY
# --------------------------------------------------

print("\n" + "=" * 55)
print("SYNTHETIC TELECOM DATA GENERATION COMPLETED")
print("=" * 55)

print(f"Incidents generated : {len(INCIDENTS)}")
print(f"Network alarms     : {len(alarms)}")
print(f"KPI records        : {len(kpis)}")
print(f"Equipment logs     : {len(logs)}")
print(f"Topology nodes     : {len(topology['nodes'])}")
print(f"Topology links     : {len(topology['links'])}")
print(f"Historical records : {len(history)}")
print(f"Runbooks           : {len(runbooks)}")

print("\nIncident scenarios:")

for incident in INCIDENTS:
    print(
        f"{incident['incident_id']} - "
        f"{incident['scenario']}"
    )

print("\nAll datasets generated successfully!")
