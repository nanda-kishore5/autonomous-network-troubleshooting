
from agents.alarm_analysis_agent import AlarmAnalysisAgent
from agents.network_correlation_agent import NetworkCorrelationAgent
from agents.root_cause_investigator import RootCauseInvestigator
from agents.remediation_advisor import RemediationAdvisor

from core.data_loader import load_incident_data


class MultiAgentOrchestrator:
    """
    Coordinates the network troubleshooting agents.

    Features:
    - Alarm analysis
    - Network correlation
    - Root cause investigation
    - Structural output validation
    - Independent equipment-log evidence analysis
    - KPI trend validation
    - Bounded retry and evidence-based correction
    - Runbook-based remediation recommendations
    - Mandatory human approval
    - No automatic network configuration changes
    """

    def __init__(self, max_attempts=2):

        self.alarm_agent = AlarmAnalysisAgent()
        self.correlation_agent = NetworkCorrelationAgent()
        self.root_cause_agent = RootCauseInvestigator()
        self.remediation_advisor = RemediationAdvisor()

        self.max_attempts = max(1, min(max_attempts, 2))

    # --------------------------------------------------
    # 1. RUN THE SPECIALIZED INVESTIGATION AGENTS
    # --------------------------------------------------

    def run_agents(self, incident_id):

        return {
            "alarm_analysis": self.alarm_agent.analyze(incident_id),

            "network_correlation": (
                self.correlation_agent.analyze(incident_id)
            ),

            "root_cause_investigation": (
                self.root_cause_agent.investigate(incident_id)
            ),
        }

    # --------------------------------------------------
    # 2. STRUCTURAL VALIDATION
    # --------------------------------------------------

    def validate_results(self, incident_id, results):

        errors = []

        required_outputs = {
            "alarm_analysis": [
                "total_alarms",
                "severity_distribution",
                "affected_components",
                "first_observed_alarm",
                "kpi_anomalies",
            ],

            "network_correlation": [
                "total_alarm_correlations",
                "correlated_alarm_pairs",
                "common_failure_domain",
            ],

            "root_cause_investigation": [
                "ranked_root_causes",
                "recommended_root_cause",
            ],
        }

        for agent_name, required_fields in required_outputs.items():

            result = results.get(agent_name)

            if not isinstance(result, dict):
                errors.append(
                    f"{agent_name} did not return a valid dictionary."
                )
                continue

            if result.get("incident_id") != incident_id:
                errors.append(
                    f"{agent_name} returned an incorrect incident ID."
                )

            for field in required_fields:

                if field not in result:
                    errors.append(
                        f"{agent_name} is missing field: {field}"
                    )

        root_result = results.get(
            "root_cause_investigation", {}
        )

        candidates = root_result.get("ranked_root_causes", [])

        if not isinstance(candidates, list) or not candidates:
            errors.append(
                "Root cause investigator returned no candidates."
            )

        elif not root_result.get("recommended_root_cause"):
            errors.append(
                "Root cause recommendation is missing."
            )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
        }

    # --------------------------------------------------
    # 3. INDEPENDENT EQUIPMENT-LOG EVIDENCE ANALYSIS
    # --------------------------------------------------

    def inspect_direct_evidence(self, data):

        scores = {}
        evidence = {}

        def add_evidence(component, points, reason):

            if component not in scores:
                scores[component] = 0
                evidence[component] = []

            scores[component] += points
            evidence[component].append(reason)

        # Equipment log evidence
        for _, log in data["logs"].iterrows():

            component = str(log["component"])
            message = str(log["message"]).lower()
            level = str(log["log_level"]).upper()

            severity_factor = (
                1.0 if level == "ERROR" else 0.6
            )

            if any(word in message for word in [
                "power", "voltage", "supply"
            ]):

                add_evidence(
                    component,
                    int(100 * severity_factor),
                    f"Direct power-system evidence: {log['message']}"
                )

            elif any(word in message for word in [
                "optical", "fiber", "receive power",
                "signal degradation"
            ]):

                add_evidence(
                    component,
                    int(100 * severity_factor),
                    f"Direct optical/fiber evidence: {log['message']}"
                )

            elif any(word in message for word in [
                "packet drops", "interface error",
                "crc error", "router interface"
            ]):

                add_evidence(
                    component,
                    int(80 * severity_factor),
                    f"Direct transport evidence: {log['message']}"
                )

            elif any(word in message for word in [
                "resource exhaustion", "overload",
                "resource congestion"
            ]):

                add_evidence(
                    component,
                    int(80 * severity_factor),
                    f"Direct resource-pressure evidence: {log['message']}"
                )

        # KPI evidence: supporting evidence weighted below
        # direct equipment-log evidence.
        kpis = data["kpis"].copy()

        if not kpis.empty:

            import pandas as pd

            kpis["timestamp"] = pd.to_datetime(
                kpis["timestamp"]
            )

            for component, group in kpis.groupby("component"):

                group = group.sort_values("timestamp")

                if "availability_pct" in group.columns:

                    values = group["availability_pct"].dropna()

                    if len(values) >= 2:

                        drop = values.iloc[0] - values.min()

                        if drop >= 10:

                            add_evidence(
                                component,
                                20,
                                f"Availability dropped by "
                                f"{drop:.1f} percentage points."
                            )

                if "optical_power_dbm" in group.columns:

                    values = group["optical_power_dbm"].dropna()

                    if not values.empty and values.min() < -7:

                        add_evidence(
                            component,
                            20,
                            f"Optical power reached "
                            f"{values.min()} dBm."
                        )

                if "cpu_utilization_pct" in group.columns:

                    values = group["cpu_utilization_pct"].dropna()

                    if not values.empty and values.max() > 85:

                        add_evidence(
                            component,
                            10,
                            f"CPU utilization reached "
                            f"{values.max()}%."
                        )

        return {
            "scores": scores,
            "evidence": evidence,
        }

    # --------------------------------------------------
    # 4. EVIDENCE CONFLICT DETECTION
    # --------------------------------------------------

    def detect_evidence_conflict(self, recommended, direct_evidence):

        scores = direct_evidence["scores"]

        if not scores:
            return {
                "conflict": False,
                "strongest_component": None,
                "reason": "No independent direct evidence available.",
            }

        strongest_component = max(
            scores,
            key=scores.get
        )

        strongest_score = scores[strongest_component]
        recommended_score = scores.get(recommended, 0)

        conflict = (
            strongest_component != recommended
            and strongest_score >= 60
            and strongest_score - recommended_score >= 30
        )

        if conflict:

            reason = (
                f"Independent evidence favors {strongest_component} "
                f"(score {strongest_score}) over the current "
                f"recommendation {recommended} "
                f"(direct evidence score {recommended_score})."
            )

        else:

            reason = (
                "No sufficiently strong independent evidence conflict "
                "was detected."
            )

        return {
            "conflict": conflict,
            "strongest_component": strongest_component,
            "reason": reason,
        }

    # --------------------------------------------------
    # 5. EVIDENCE-BASED SELF-CORRECTION
    # --------------------------------------------------

    def apply_evidence_correction(
        self,
        root_result,
        direct_evidence,
        conflict
    ):

        if not conflict["conflict"]:
            return {
                "corrected": False,
                "original_recommendation": (
                    root_result["recommended_root_cause"]
                ),
                "final_recommendation": (
                    root_result["recommended_root_cause"]
                ),
                "reason": "No correction was necessary.",
            }

        original = root_result["recommended_root_cause"]

        corrected_component = conflict["strongest_component"]

        candidates = root_result["ranked_root_causes"]

        matching_candidate = next(
            (
                candidate
                for candidate in candidates
                if candidate["component"] == corrected_component
            ),
            None
        )

        if matching_candidate:

            for reason in direct_evidence["evidence"][
                corrected_component
            ]:

                if reason not in matching_candidate["evidence"]:
                    matching_candidate["evidence"].append(reason)

            matching_candidate["score"] += (
                direct_evidence["scores"][corrected_component]
            )

        else:

            candidates.append({
                "component": corrected_component,
                "score": direct_evidence["scores"][
                    corrected_component
                ],
                "evidence": direct_evidence["evidence"][
                    corrected_component
                ],
            })

        candidates.sort(
            key=lambda candidate: candidate["score"],
            reverse=True
        )

        root_result["recommended_root_cause"] = corrected_component

        return {
            "corrected": True,
            "original_recommendation": original,
            "final_recommendation": corrected_component,
            "reason": conflict["reason"],
        }

    # --------------------------------------------------
    # 6. QUALITATIVE EVIDENCE AGREEMENT
    # --------------------------------------------------

    def assess_evidence_agreement(
        self,
        recommended,
        direct_evidence,
        alarm_result
    ):

        direct_match = (
            recommended in direct_evidence["scores"]
            and direct_evidence["scores"][recommended] >= 60
        )

        alarm_match = (
            recommended in alarm_result["affected_components"]
        )

        if direct_match and alarm_match:
            return "High"

        if direct_match or alarm_match:
            return "Moderate"

        return "Low"

    # --------------------------------------------------
    # 7. BUILD FINAL REPORT INCLUDING REMEDIATION
    # --------------------------------------------------

    def build_report(
        self,
        incident_id,
        results,
        validation,
        attempt_count,
        correction,
        conflict,
        direct_evidence
    ):

        alarm = results["alarm_analysis"]

        correlation = results["network_correlation"]

        root = results["root_cause_investigation"]

        recommended = root["recommended_root_cause"]

        # Generate recommendations using the FINAL root cause,
        # including any evidence-based correction.
        remediation = self.remediation_advisor.advise(
            incident_id,
            recommended
        )

        warnings = []

        if conflict["conflict"] and not correction["corrected"]:

            warnings.append(conflict["reason"])

        if not direct_evidence["scores"]:

            warnings.append(
                "No independent direct equipment-log evidence was found."
            )

        if correlation["common_failure_domain"][
            "correlation_strength"
        ] == "Weak":

            warnings.append(
                "Network correlation is weak. Manual topology review "
                "is recommended."
            )

        agreement = self.assess_evidence_agreement(
            recommended,
            direct_evidence,
            alarm
        )

        if agreement == "Low":

            warnings.append(
                "Limited independent evidence supports the final "
                "root cause. Additional investigation is recommended."
            )

        if not remediation["runbook_found"]:

            warnings.append(
                "No matching remediation runbook was found. "
                "Manual engineering review is required."
            )

        return {

            "incident_id": incident_id,

            "system": "Autonomous Network Troubleshooting System",

            "execution_status": "Completed",

            "validation": validation,

            "attempt_count": attempt_count,

            "self_correction": correction,

            "evidence_agreement": agreement,

            "root_cause": {
                "recommended_component": recommended,
                "ranked_candidates": root["ranked_root_causes"],
            },

            "alarm_summary": {
                "total_alarms": alarm["total_alarms"],
                "severity_distribution": (
                    alarm["severity_distribution"]
                ),
                "affected_components": (
                    alarm["affected_components"]
                ),
                "first_observed_alarm": (
                    alarm["first_observed_alarm"]
                ),
                "kpi_anomaly_count": (
                    alarm["kpi_anomaly_count"]
                ),
            },

            "correlation_summary": {
                "total_correlations": (
                    correlation["total_alarm_correlations"]
                ),
                "topologically_connected_pairs": (
                    correlation["topologically_connected_pairs"]
                ),
                "failure_domain": (
                    correlation["common_failure_domain"]
                ),
            },

            "independent_evidence": direct_evidence,

            "remediation": remediation,

            "warnings": warnings,

            "human_review_required": True,

            "automatic_remediation_executed": False,
        }

    # --------------------------------------------------
    # 8. MAIN ORCHESTRATION AND BOUNDED RETRY
    # --------------------------------------------------

    def investigate(self, incident_id):

        last_validation = None

        for attempt in range(1, self.max_attempts + 1):

            results = self.run_agents(incident_id)

            validation = self.validate_results(
                incident_id,
                results
            )

            last_validation = validation

            if not validation["valid"]:
                continue

            data = load_incident_data(incident_id)

            direct_evidence = self.inspect_direct_evidence(data)

            root_result = results["root_cause_investigation"]

            conflict = self.detect_evidence_conflict(
                root_result["recommended_root_cause"],
                direct_evidence
            )

            correction = {
                "corrected": False,
                "original_recommendation": (
                    root_result["recommended_root_cause"]
                ),
                "final_recommendation": (
                    root_result["recommended_root_cause"]
                ),
                "reason": "No correction necessary.",
            }

            if conflict["conflict"]:

                if attempt < self.max_attempts:

                    # Re-run root cause investigation once.
                    # Independently adjudicate strong direct evidence.
                    root_result = self.root_cause_agent.investigate(
                        incident_id
                    )

                    results["root_cause_investigation"] = root_result

                    correction = self.apply_evidence_correction(
                        root_result,
                        direct_evidence,
                        conflict
                    )

                else:

                    correction = self.apply_evidence_correction(
                        root_result,
                        direct_evidence,
                        conflict
                    )

            return self.build_report(
                incident_id,
                results,
                validation,
                attempt,
                correction,
                conflict,
                direct_evidence
            )

        return {
            "incident_id": incident_id,
            "execution_status": "Validation Failed",
            "validation": last_validation,
            "attempt_count": self.max_attempts,
            "human_review_required": True,
            "automatic_remediation_executed": False,
        }


# ------------------------------------------------------
# EXECUTION
# ------------------------------------------------------

if __name__ == "__main__":

    orchestrator = MultiAgentOrchestrator(max_attempts=2)

    incident_id = "INC-1024"

    report = orchestrator.investigate(incident_id)

    print("\n" + "=" * 65)
    print("       AUTONOMOUS NETWORK TROUBLESHOOTING SYSTEM")
    print("=" * 65)

    print("\nIncident:", report["incident_id"])

    print("Execution Status:", report["execution_status"])

    print(
        "Validation Passed:",
        report["validation"]["valid"]
    )

    print("Investigation Attempts:", report["attempt_count"])

    if report["execution_status"] == "Completed":

        print("\n--- ROOT CAUSE ASSESSMENT ---")

        print(
            "Recommended Root Cause:",
            report["root_cause"]["recommended_component"]
        )

        print(
            "Evidence Agreement:",
            report["evidence_agreement"]
        )

        print("\nRanked Candidates:")

        for index, candidate in enumerate(
            report["root_cause"]["ranked_candidates"],
            start=1
        ):

            print(
                f"{index}. {candidate['component']} "
                f"| Evidence Score: {candidate['score']}"
            )

        print("\n--- SELF-CORRECTION ---")

        print(
            "Correction Applied:",
            report["self_correction"]["corrected"]
        )

        print(
            "Original Recommendation:",
            report["self_correction"]["original_recommendation"]
        )

        print(
            "Final Recommendation:",
            report["self_correction"]["final_recommendation"]
        )

        print(
            "Reason:",
            report["self_correction"]["reason"]
        )

        print("\n--- ALARM SUMMARY ---")

        print(
            "Total Alarms:",
            report["alarm_summary"]["total_alarms"]
        )

        print(
            "Affected Components:",
            ", ".join(
                report["alarm_summary"]["affected_components"]
            )
        )

        print(
            "KPI Anomalies:",
            report["alarm_summary"]["kpi_anomaly_count"]
        )

        print("\n--- NETWORK CORRELATION ---")

        print(
            "Correlated Alarm Pairs:",
            report["correlation_summary"]["total_correlations"]
        )

        print(
            "Topologically Connected Pairs:",
            report["correlation_summary"][
                "topologically_connected_pairs"
            ]
        )

        print("\n--- REMEDIATION RECOMMENDATIONS ---")

        remediation = report["remediation"]

        print("Runbook Found:", remediation["runbook_found"])
        print("Runbook ID:", remediation["runbook_id"])
        print("Condition:", remediation["condition"])

        print("Recommended Actions:")

        for index, action in enumerate(
            remediation["recommended_actions"],
            start=1
        ):
            print(f"{index}. {action}")

        print(
            "Human Approval Required:",
            remediation["requires_human_approval"]
        )

        print(
            "Automatic Remediation Executed:",
            remediation["automatic_remediation_executed"]
        )

        print("\n--- WARNINGS ---")

        if report["warnings"]:

            for warning in report["warnings"]:
                print("-", warning)

        else:
            print("No validation warnings.")

        print("\nHuman Review Required:", report["human_review_required"])

        print(
            "Automatic Remediation:",
            report["automatic_remediation_executed"]
        )

    else:

        print("\nValidation Errors:")

        for error in report["validation"]["errors"]:
            print("-", error)

    print("\nOrchestration completed.")
