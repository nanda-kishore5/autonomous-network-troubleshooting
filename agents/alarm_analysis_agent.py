
import pandas as pd

from core.data_loader import load_incident_data


class AlarmAnalysisAgent:
    """
    Agent 1: Alarm Analysis Agent

    Responsibilities:
    - Examine network alarms.
    - Identify alarm severity.
    - Group alarms by component.
    - Identify the first observed alarm.
    - Detect abnormal KPI measurements.
    - Produce an investigation report.
    """

    def __init__(self):

        self.kpi_thresholds = {
            "latency_ms": 100,
            "packet_loss_pct": 1.0,
            "availability_pct": 98.0,
            "cpu_utilization_pct": 85.0,
            "optical_power_dbm": -7.0,
        }

    def analyze(self, incident_id):

        # Load incident datasets
        data = load_incident_data(incident_id)

        alarms = data["alarms"].copy()
        kpis = data["kpis"].copy()

        # Convert timestamps
        alarms["timestamp"] = pd.to_datetime(
            alarms["timestamp"]
        )

        kpis["timestamp"] = pd.to_datetime(
            kpis["timestamp"]
        )

        # Sort alarms chronologically
        alarms = alarms.sort_values("timestamp")

        # ---------------------------------------
        # 1. ALARM SEVERITY ANALYSIS
        # ---------------------------------------

        severity_counts = (
            alarms["severity"]
            .value_counts()
            .to_dict()
        )

        # ---------------------------------------
        # 2. COMPONENT ANALYSIS
        # ---------------------------------------

        component_counts = (
            alarms["component"]
            .value_counts()
            .to_dict()
        )

        affected_components = list(
            component_counts.keys()
        )

        # ---------------------------------------
        # 3. FIRST OBSERVED ALARM
        # ---------------------------------------

        first_alarm = alarms.iloc[0]

        first_alarm_details = {
            "component": first_alarm["component"],
            "alarm_name": first_alarm["alarm_name"],
            "timestamp": first_alarm["timestamp"].isoformat(),
            "severity": first_alarm["severity"],
        }

        # ---------------------------------------
        # 4. KPI ANOMALY DETECTION
        # ---------------------------------------

        findings = []

        for _, row in kpis.iterrows():

            for metric, threshold in self.kpi_thresholds.items():

                value = float(row[metric])

                abnormal = False
                condition = ""

                if metric == "optical_power_dbm":

                    abnormal = value < threshold
                    condition = f"Below {threshold} dBm"

                elif metric == "availability_pct":

                    abnormal = value < threshold
                    condition = f"Below {threshold}%"

                else:

                    abnormal = value > threshold
                    condition = f"Above {threshold}"

                if abnormal:

                    findings.append({
                        "component": row["component"],
                        "metric": metric,
                        "value": value,
                        "condition": condition,
                        "timestamp": row["timestamp"].isoformat(),
                    })

        # ---------------------------------------
        # 5. ALARM TIMELINE
        # ---------------------------------------

        timeline = []

        for _, row in alarms.iterrows():

            timeline.append({
                "timestamp": row["timestamp"].isoformat(),
                "component": row["component"],
                "alarm": row["alarm_name"],
                "severity": row["severity"],
            })

        # ---------------------------------------
        # 6. INVESTIGATION REPORT
        # ---------------------------------------

        result = {

            "incident_id": incident_id,

            "agent": "Alarm Analysis Agent",

            "total_alarms": len(alarms),

            "severity_distribution": severity_counts,

            "component_alarm_counts": component_counts,

            "affected_components": affected_components,

            "first_observed_alarm": first_alarm_details,

            "kpi_anomaly_count": len(findings),

            "kpi_anomalies": findings,

            "alarm_timeline": timeline,

            "investigation_status": "Completed",
        }

        return result


# -------------------------------------------
# EXECUTION
# -------------------------------------------

if __name__ == "__main__":

    agent = AlarmAnalysisAgent()

    result = agent.analyze("INC-1024")

    print("\n====================================")
    print("       ALARM ANALYSIS AGENT")
    print("====================================")

    print("Incident:", result["incident_id"])

    print("Total alarms:", result["total_alarms"])

    print(
        "Affected components:",
        result["affected_components"]
    )

    print(
        "Severity distribution:",
        result["severity_distribution"]
    )

    print(
        "First observed alarm:",
        result["first_observed_alarm"]
    )

    print(
        "KPI anomalies:",
        result["kpi_anomaly_count"]
    )

    print("\nALARM TIMELINE")

    for event in result["alarm_timeline"]:

        print(
            event["timestamp"],
            "|",
            event["component"],
            "|",
            event["alarm"],
            "|",
            event["severity"]
        )

    print("\nAlarm investigation completed!")
