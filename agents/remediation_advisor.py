
from core.data_loader import load_incident_data


class RemediationAdvisor:
    """
    Selects the troubleshooting runbook matching the
    root-cause component. Recommendations only;
    no network changes are executed.
    """

    def advise(self, incident_id, recommended_component):
        data = load_incident_data(incident_id)
        runbooks = data["runbooks"]

        matching_runbook = next(
            (
                runbook
                for runbook in runbooks
                if runbook["component"].strip().lower()
                == recommended_component.strip().lower()
            ),
            None,
        )

        if matching_runbook is None:
            return {
                "incident_id": incident_id,
                "recommended_component": recommended_component,
                "runbook_found": False,
                "runbook_id": None,
                "condition": None,
                "indicators": [],
                "recommended_actions": [
                    "No matching runbook found.",
                    "Escalate the investigation to an authorized network engineer.",
                ],
                "requires_human_approval": True,
                "automatic_remediation_executed": False,
            }

        return {
            "incident_id": incident_id,
            "recommended_component": recommended_component,
            "runbook_found": True,
            "runbook_id": matching_runbook["runbook_id"],
            "condition": matching_runbook["condition"],
            "indicators": matching_runbook["indicators"],
            "recommended_actions": matching_runbook["recommended_actions"],
            "requires_human_approval": matching_runbook[
                "requires_human_approval"
            ],
            "automatic_remediation_executed": False,
        }


if __name__ == "__main__":
    advisor = RemediationAdvisor()

    test_cases = {
        "INC-1024": "Fiber Backhaul",
        "INC-1025": "5G RAN",
        "INC-1026": "5G Core",
        "INC-1027": "Transport Router",
        "INC-1028": "RAN Aggregation",
    }

    print("\nREMEDIATION ADVISOR TEST")
    print("=" * 55)

    for incident_id, component in test_cases.items():
        result = advisor.advise(incident_id, component)

        print(
            f"{incident_id} -> {result['recommended_component']} "
            f"| Runbook: {result['runbook_id']} "
            f"| Found: {result['runbook_found']} "
            f"| Human approval: {result['requires_human_approval']}"
        )
