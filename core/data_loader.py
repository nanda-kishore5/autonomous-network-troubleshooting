
import json
from pathlib import Path

import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Main dataset directory
DATA_DIR = PROJECT_ROOT / "data"


def load_incident_data(incident_id):
    """
    Load all network datasets and return
    records belonging to the selected incident.
    """

    # Load CSV datasets
    alarms = pd.read_csv(
        DATA_DIR / "alarms" / "network_alarms.csv"
    )

    kpis = pd.read_csv(
        DATA_DIR / "kpis" / "kpi_telemetry.csv"
    )

    logs = pd.read_csv(
        DATA_DIR / "logs" / "equipment_logs.csv"
    )

    history = pd.read_csv(
        DATA_DIR / "history" / "incident_history.csv"
    )

    catalog = pd.read_csv(
        DATA_DIR / "history" / "incident_catalog.csv"
    )

    # Load JSON datasets
    with open(
        DATA_DIR / "topology" / "network_topology.json",
        encoding="utf-8"
    ) as file:
        topology = json.load(file)

    with open(
        DATA_DIR / "runbooks" / "troubleshooting_runbooks.json",
        encoding="utf-8"
    ) as file:
        runbooks = json.load(file)

    # Filter selected incident
    incident_alarms = alarms[
        alarms["incident_id"] == incident_id
    ].copy()

    incident_kpis = kpis[
        kpis["incident_id"] == incident_id
    ].copy()

    incident_logs = logs[
        logs["incident_id"] == incident_id
    ].copy()

    incident_catalog = catalog[
        catalog["incident_id"] == incident_id
    ].copy()

    if incident_catalog.empty:
        raise ValueError(
            f"Incident {incident_id} was not found."
        )

    if incident_alarms.empty:
        raise ValueError(
            f"No alarms found for {incident_id}."
        )

    return {
        "incident_id": incident_id,
        "alarms": incident_alarms,
        "kpis": incident_kpis,
        "logs": incident_logs,
        "history": history,
        "catalog": incident_catalog.iloc[0].to_dict(),
        "topology": topology,
        "runbooks": runbooks,
    }
