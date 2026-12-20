
import pytest

from core.data_loader import load_incident_data
from agents.alarm_analysis_agent import AlarmAnalysisAgent
from agents.network_correlation_agent import NetworkCorrelationAgent
from agents.root_cause_investigator import RootCauseInvestigator
from agents.remediation_advisor import RemediationAdvisor
from agents.orchestrator import MultiAgentOrchestrator


# ============================================================
# EXPECTED INCIDENT RESULTS
# ============================================================

EXPECTED_ROOT_CAUSES = {
    "INC-1024": "Fiber Backhaul",
    "INC-1025": "5G RAN",
    "INC-1026": "5G Core",
    "INC-1027": "Transport Router",
    "INC-1028": "RAN Aggregation",
}

EXPECTED_RUNBOOKS = {
    "INC-1024": "RB-001",
    "INC-1025": "RB-002",
    "INC-1026": "RB-003",
    "INC-1027": "RB-004",
    "INC-1028": "RB-005",
}


# ============================================================
# DATA LOADING TESTS
# ============================================================

@pytest.mark.parametrize(
    "incident_id, expected_root_cause",
    EXPECTED_ROOT_CAUSES.items()
)
def test_incident_data_loads(incident_id, expected_root_cause):

    data = load_incident_data(incident_id)

    assert data["incident_id"] == incident_id
    assert not data["alarms"].empty
    assert not data["kpis"].empty
    assert data["catalog"]["incident_id"] == incident_id


# ============================================================
# ALARM ANALYSIS AGENT TESTS
# ============================================================

@pytest.mark.parametrize(
    "incident_id",
    EXPECTED_ROOT_CAUSES
)
def test_alarm_analysis_agent(incident_id):

    result = AlarmAnalysisAgent().analyze(incident_id)

    assert result["incident_id"] == incident_id
    assert result["total_alarms"] > 0
    assert result["affected_components"]
    assert result["investigation_status"] == "Completed"


# ============================================================
# NETWORK CORRELATION AGENT TESTS
# ============================================================

@pytest.mark.parametrize(
    "incident_id",
    EXPECTED_ROOT_CAUSES
)
def test_network_correlation_agent(incident_id):

    result = NetworkCorrelationAgent().analyze(incident_id)

    assert result["incident_id"] == incident_id
    assert result["total_alarm_events"] > 0
    assert result["total_alarm_correlations"] >= 0
    assert result["investigation_status"] == "Completed"


# ============================================================
# ROOT CAUSE INVESTIGATOR TESTS
# ============================================================

@pytest.mark.parametrize(
    "incident_id, expected_root_cause",
    EXPECTED_ROOT_CAUSES.items()
)
def test_root_cause_investigator(
    incident_id,
    expected_root_cause
):

    result = RootCauseInvestigator().investigate(incident_id)

    assert result["incident_id"] == incident_id

    assert (
        result["recommended_root_cause"]
        == expected_root_cause
    )

    assert result["ranked_root_causes"]


# ============================================================
# REMEDIATION ADVISOR TESTS
# ============================================================

@pytest.mark.parametrize(
    "incident_id, expected_root_cause",
    EXPECTED_ROOT_CAUSES.items()
)
def test_remediation_advisor(
    incident_id,
    expected_root_cause
):

    advisor = RemediationAdvisor()

    result = advisor.advise(
        incident_id,
        expected_root_cause
    )

    assert result["incident_id"] == incident_id

    assert (
        result["recommended_component"]
        == expected_root_cause
    )

    assert result["runbook_found"] is True

    assert (
        result["runbook_id"]
        == EXPECTED_RUNBOOKS[incident_id]
    )

    assert result["condition"]
    assert result["indicators"]
    assert result["recommended_actions"]

    assert result["requires_human_approval"] is True

    assert (
        result["automatic_remediation_executed"]
        is False
    )


# ============================================================
# ORCHESTRATOR END-TO-END TESTS
# ============================================================

@pytest.mark.parametrize(
    "incident_id, expected_root_cause",
    EXPECTED_ROOT_CAUSES.items()
)
def test_orchestrator_end_to_end(
    incident_id,
    expected_root_cause
):

    report = MultiAgentOrchestrator().investigate(
        incident_id
    )

    assert report["incident_id"] == incident_id

    assert report["execution_status"] == "Completed"

    assert report["validation"]["valid"] is True

    assert (
        report["root_cause"]["recommended_component"]
        == expected_root_cause
    )

    assert report["root_cause"]["ranked_candidates"]

    assert report["attempt_count"] >= 1

    # Verify remediation integration.
    remediation = report["remediation"]

    assert remediation["runbook_found"] is True

    assert (
        remediation["recommended_component"]
        == expected_root_cause
    )

    assert (
        remediation["runbook_id"]
        == EXPECTED_RUNBOOKS[incident_id]
    )

    assert remediation["recommended_actions"]

    # Safety checks: no automatic network changes.
    assert report["human_review_required"] is True

    assert report["automatic_remediation_executed"] is False

    assert remediation["requires_human_approval"] is True

    assert (
        remediation["automatic_remediation_executed"]
        is False
    )


# ============================================================
# SELF-CORRECTION TEST
# ============================================================

def test_orchestrator_self_correction(monkeypatch):

    import agents.orchestrator as orchestrator_module

    # Simulate an investigator that consistently gives
    # an incorrect recommendation for this test.

    def incorrect_investigation(self, incident_id):

        return {
            "incident_id": incident_id,
            "recommended_root_cause": "5G RAN",
            "ranked_root_causes": [
                {
                    "component": "5G RAN",
                    "score": 200,
                    "evidence": [
                        "Intentionally incorrect recommendation for testing."
                    ],
                }
            ],
        }

    # Replace the real investigator only during this test.

    monkeypatch.setattr(
        orchestrator_module.RootCauseInvestigator,
        "investigate",
        incorrect_investigation,
    )

    report = orchestrator_module.MultiAgentOrchestrator(
        max_attempts=2
    ).investigate("INC-1028")

    correction = report["self_correction"]

    assert report["execution_status"] == "Completed"

    assert report["validation"]["valid"] is True

    assert correction["corrected"] is True

    assert correction["original_recommendation"] == "5G RAN"

    assert correction["final_recommendation"] == "RAN Aggregation"

    assert (
        report["root_cause"]["recommended_component"]
        == "RAN Aggregation"
    )

    # Verify remediation follows the corrected root cause.
    assert report["remediation"]["runbook_found"] is True

    assert report["remediation"]["runbook_id"] == "RB-005"

    assert (
        report["remediation"]["recommended_component"]
        == "RAN Aggregation"
    )

    # Safety checks.
    assert report["human_review_required"] is True

    assert report["automatic_remediation_executed"] is False

    assert report["remediation"]["requires_human_approval"] is True

    assert (
        report["remediation"]["automatic_remediation_executed"]
        is False
    )
