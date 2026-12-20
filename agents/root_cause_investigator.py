
import pandas as pd

from core.data_loader import load_incident_data


class RootCauseInvestigator:

    def __init__(self):
        self.component_scores = {}

    def add_score(self, component, points, reason):
        if component not in self.component_scores:
            self.component_scores[component] = {
                "score": 0,
                "evidence": []
            }

        self.component_scores[component]["score"] += points
        self.component_scores[component]["evidence"].append(reason)

    # --------------------------------------------------
    # 1. EQUIPMENT LOG ANALYSIS
    # --------------------------------------------------

    def analyze_equipment_logs(self, logs):

        for _, log in logs.iterrows():

            component = str(log["component"])
            message = str(log["message"]).lower()
            level = str(log.get("log_level", "")).upper()

            # Power problems
            if any(word in message for word in [
                "power", "voltage", "supply"
            ]):
                points = 70 if level == "ERROR" else 35

                self.add_score(
                    component,
                    points,
                    f"Power-related equipment evidence ({level}): "
                    f"{log['message']}"
                )

            # Optical and fiber problems
            elif any(word in message for word in [
                "optical", "fiber", "signal degradation",
                "receive power"
            ]):
                points = 40 if level == "ERROR" else 30

                self.add_score(
                    component,
                    points,
                    f"Optical/fiber evidence ({level}): "
                    f"{log['message']}"
                )

            # Transport problems
            elif any(word in message for word in [
                "packet loss", "packet drops",
                "interface error", "router"
            ]):
                points = 25 if level == "ERROR" else 15

                self.add_score(
                    component,
                    points,
                    f"Transport evidence ({level}): "
                    f"{log['message']}"
                )

            # CPU and resource problems
            elif any(word in message for word in [
                "overload", "resource exhaustion", "cpu"
            ]):
                self.add_score(
                    component,
                    25,
                    f"Resource pressure: {log['message']}"
                )

    # --------------------------------------------------
    # 2. KPI ANALYSIS
    # --------------------------------------------------

    def analyze_kpi_evidence(self, kpis):

        if kpis.empty:
            return

        kpis = kpis.copy()
        kpis["timestamp"] = pd.to_datetime(kpis["timestamp"])

        for component, group in kpis.groupby("component"):

            group = group.sort_values("timestamp")

            # Optical power
            if "optical_power_dbm" in group.columns:
                values = group["optical_power_dbm"].dropna()

                if not values.empty and values.min() < -7:
                    self.add_score(
                        component,
                        30,
                        f"Optical power deteriorated to "
                        f"{values.min()} dBm."
                    )

            # Packet loss
            if "packet_loss_pct" in group.columns:
                values = group["packet_loss_pct"].dropna()

                if not values.empty and values.max() > 1:
                    self.add_score(
                        component,
                        10,
                        f"Packet loss reached {values.max()}%."
                    )

            # Latency
            if "latency_ms" in group.columns:
                values = group["latency_ms"].dropna()

                if not values.empty and values.max() > 100:
                    self.add_score(
                        component,
                        10,
                        f"Latency reached {values.max()} ms."
                    )

            # CPU utilization
            if "cpu_utilization_pct" in group.columns:
                values = group["cpu_utilization_pct"].dropna()

                if not values.empty and values.max() > 85:
                    self.add_score(
                        component,
                        10,
                        f"CPU utilization reached {values.max()}%."
                    )

            # Availability degradation
            if "availability_pct" in group.columns:
                values = group["availability_pct"].dropna()

                if len(values) >= 2:

                    initial = values.iloc[0]
                    minimum = values.min()
                    degradation = initial - minimum

                    if minimum < 98:
                        self.add_score(
                            component,
                            20,
                            f"Availability dropped to {minimum}%."
                        )

                    if degradation >= 10:
                        self.add_score(
                            component,
                            20,
                            f"Availability degraded by "
                            f"{degradation:.1f} percentage points."
                        )

    # --------------------------------------------------
    # 3. ALARM TIMELINE ANALYSIS
    # --------------------------------------------------

    def analyze_alarm_sequence(self, alarms):

        if alarms.empty:
            return

        alarms = alarms.copy()
        alarms["timestamp"] = pd.to_datetime(alarms["timestamp"])
        alarms = alarms.sort_values("timestamp")

        first_alarm = alarms.iloc[0]

        component = str(first_alarm["component"])

        self.add_score(
            component,
            20,
            "Component generated the earliest incident alarm."
        )

    # --------------------------------------------------
    # 4. HISTORICAL INCIDENT MATCHING
    # --------------------------------------------------

    def analyze_historical_incidents(self, history, alarms):

        if history.empty or alarms.empty:
            return

        alarm_components = set(
            alarms["component"].astype(str).str.lower()
        )

        for _, row in history.iterrows():

            component = str(row["component"])

            if component.lower() in alarm_components:

                self.add_score(
                    component,
                    10,
                    f"Historical incident match: "
                    f"{row['root_cause']}. "
                    f"Previous resolution: {row['resolution']}"
                )

    # --------------------------------------------------
    # 5. ROOT CAUSE INVESTIGATION
    # --------------------------------------------------

    def investigate(self, incident_id):

        data = load_incident_data(incident_id)

        self.component_scores = {}

        self.analyze_equipment_logs(data["logs"])

        self.analyze_kpi_evidence(data["kpis"])

        self.analyze_alarm_sequence(data["alarms"])

        self.analyze_historical_incidents(
            data["history"],
            data["alarms"]
        )

        ranked = sorted(
            self.component_scores.items(),
            key=lambda item: item[1]["score"],
            reverse=True
        )

        results = []

        for component, details in ranked:

            results.append({
                "component": component,
                "score": details["score"],
                "evidence": details["evidence"]
            })

        return {
            "incident_id": incident_id,
            "ranked_root_causes": results,
            "recommended_root_cause": (
                results[0]["component"]
                if results else "Undetermined"
            )
        }


# ------------------------------------------------------
# EXECUTION
# ------------------------------------------------------

if __name__ == "__main__":

    agent = RootCauseInvestigator()

    result = agent.investigate("INC-1024")

    print("\n========================================")
    print("       ROOT CAUSE INVESTIGATOR")
    print("========================================")

    print(f"Incident: {result['incident_id']}")

    print("\nRANKED ROOT CAUSE CANDIDATES")

    for index, candidate in enumerate(
        result["ranked_root_causes"],
        start=1
    ):

        print(
            f"\n{index}. {candidate['component']} "
            f"| Evidence score: {candidate['score']}"
        )

        for evidence in candidate["evidence"]:
            print(f"   - {evidence}")

    print("\nRECOMMENDED ROOT CAUSE")

    print(result["recommended_root_cause"])

    print("\nRoot cause investigation completed!")
