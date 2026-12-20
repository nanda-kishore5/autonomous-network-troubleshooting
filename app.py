
from pathlib import Path

import pandas as pd
import streamlit as st

from core.data_loader import load_incident_data
from agents.orchestrator import MultiAgentOrchestrator


# ============================================================
# PAGE CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Autonomous Network Troubleshooting",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# HEADER
# ============================================================

st.title("📡 Autonomous AI Network Troubleshooting")

st.caption(
    "Telecom Network Monitoring | Root Cause Analysis | "
    "Evidence-Based Investigation"
)

st.divider()


# ============================================================
# LOAD INCIDENT CATALOG
# ============================================================

@st.cache_data
def get_incident_catalog():

    catalog_path = (
        PROJECT_ROOT
        / "data"
        / "history"
        / "incident_catalog.csv"
    )

    catalog = pd.read_csv(catalog_path)

    if "incident_id" not in catalog.columns:
        raise ValueError("incident_id column is missing.")

    return catalog


try:

    catalog = get_incident_catalog()

    incident_ids = (
        catalog["incident_id"]
        .dropna()
        .astype(str)
        .tolist()
    )

    if not incident_ids:
        st.error("No incidents found.")
        st.stop()

except Exception as error:

    st.error(f"Unable to load incident catalog: {error}")
    st.stop()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("Investigation Center")

selected_incident = st.sidebar.selectbox(
    "Select Network Incident",
    incident_ids
)

incident_info = catalog[
    catalog["incident_id"].astype(str) == selected_incident
].iloc[0]

st.sidebar.divider()
st.sidebar.subheader("Incident Information")

for column in incident_info.index:

    if column != "incident_id":

        st.sidebar.write(
            f"**{column.replace('_', ' ').title()}:** "
            f"{incident_info[column]}"
        )

st.sidebar.divider()

run_investigation = st.sidebar.button(
    "🚀 Run AI Investigation",
    type="primary",
    use_container_width=True
)

st.sidebar.caption(
    "Human approval is required before network remediation."
)


# ============================================================
# LOAD INCIDENT DATA
# ============================================================

try:

    incident_data = load_incident_data(selected_incident)

except Exception as error:

    st.error(f"Unable to load incident data: {error}")
    st.stop()


# ============================================================
# INCIDENT OVERVIEW
# ============================================================

st.header(f"Incident Overview — {selected_incident}")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Network Alarms",
    len(incident_data["alarms"])
)

col2.metric(
    "KPI Records",
    len(incident_data["kpis"])
)

col3.metric(
    "Equipment Logs",
    len(incident_data["logs"])
)


# ============================================================
# RAW NETWORK EVIDENCE
# ============================================================

st.divider()
st.header("1. Network Evidence")

alarm_tab, kpi_tab, log_tab = st.tabs(
    [
        "🚨 Network Alarms",
        "📊 KPI Telemetry",
        "🛠️ Equipment Logs"
    ]
)

with alarm_tab:

    st.subheader("Network Alarm Records")

    st.dataframe(
        incident_data["alarms"],
        use_container_width=True,
        hide_index=True
    )

with kpi_tab:

    st.subheader("Network KPI Telemetry")

    st.dataframe(
        incident_data["kpis"],
        use_container_width=True,
        hide_index=True
    )

with log_tab:

    st.subheader("Equipment Logs")

    st.dataframe(
        incident_data["logs"],
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# INVESTIGATION
# ============================================================

st.divider()
st.header("2. AI Investigation")

if run_investigation:

    try:

        with st.spinner(
            "AI agents are analyzing alarms, network correlations, "
            "KPIs, equipment logs, and troubleshooting runbooks..."
        ):

            orchestrator = MultiAgentOrchestrator()

            report = orchestrator.investigate(
                selected_incident
            )

        if report["execution_status"] != "Completed":

            st.error("Investigation validation failed.")

            for error in report.get(
                "validation", {}
            ).get("errors", []):

                st.write(f"- {error}")

            st.stop()

        st.success("Investigation completed successfully.")

        # ----------------------------------------------------
        # EXTRACT REPORT SECTIONS
        # ----------------------------------------------------

        root_cause = report["root_cause"]

        correction = report["self_correction"]

        alarm_summary = report["alarm_summary"]

        correlation = report["correlation_summary"]

        independent = report["independent_evidence"]

        remediation = report["remediation"]

        validation = report["validation"]

        # ----------------------------------------------------
        # ROOT CAUSE ASSESSMENT
        # ----------------------------------------------------

        st.subheader("Root Cause Assessment")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Recommended Root Cause",
            root_cause["recommended_component"]
        )

        col2.metric(
            "Evidence Agreement",
            report["evidence_agreement"]
        )

        col3.metric(
            "Investigation Attempts",
            report["attempt_count"]
        )

        st.markdown("### Ranked Root Cause Candidates")

        candidates = root_cause.get(
            "ranked_candidates", []
        )

        if candidates:

            candidate_df = pd.DataFrame([
                {
                    "Rank": index + 1,
                    "Component": item["component"],
                    "Evidence Score": item["score"],
                    "Supporting Evidence": "; ".join(
                        item.get("evidence", [])
                    )
                }
                for index, item in enumerate(candidates)
            ])

            st.dataframe(
                candidate_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No root cause candidates were returned."
            )

        st.caption(
            "Evidence scores are heuristic ranking values, "
            "not statistical confidence percentages."
        )

        # ----------------------------------------------------
        # SELF-CORRECTION
        # ----------------------------------------------------

        st.divider()
        st.subheader("3. Self-Correction Results")

        if correction["corrected"]:

            st.warning(
                "The system corrected its initial recommendation."
            )

        else:

            st.success(
                "No correction was necessary."
            )

        col1, col2 = st.columns(2)

        col1.write("**Original Recommendation**")

        col1.write(
            correction["original_recommendation"]
        )

        col2.write("**Final Recommendation**")

        col2.write(
            correction["final_recommendation"]
        )

        st.write(
            "**Correction Applied:**",
            correction["corrected"]
        )

        st.info(correction["reason"])

        # ----------------------------------------------------
        # ALARM ANALYSIS
        # ----------------------------------------------------

        st.divider()
        st.subheader("4. Alarm Analysis")

        col1, col2 = st.columns(2)

        col1.metric(
            "Total Alarms",
            alarm_summary["total_alarms"]
        )

        col2.metric(
            "KPI Anomalies",
            alarm_summary["kpi_anomaly_count"]
        )

        st.write(
            "**Affected Components:**",
            ", ".join(
                alarm_summary["affected_components"]
            )
        )

        st.markdown("#### Alarm Severity Distribution")

        severity = alarm_summary["severity_distribution"]

        if severity:

            severity_df = pd.DataFrame([
                {
                    "Severity": key,
                    "Alarm Count": value
                }
                for key, value in severity.items()
            ])

            st.dataframe(
                severity_df,
                use_container_width=True,
                hide_index=True
            )

        # ----------------------------------------------------
        # NETWORK CORRELATION
        # ----------------------------------------------------

        st.divider()
        st.subheader("5. Network Correlation")

        col1, col2 = st.columns(2)

        col1.metric(
            "Correlated Alarm Pairs",
            correlation["total_correlations"]
        )

        col2.metric(
            "Topologically Connected Pairs",
            correlation["topologically_connected_pairs"]
        )

        failure_domain = correlation["failure_domain"]

        st.write(
            "**Correlation Strength:**",
            failure_domain["correlation_strength"]
        )

        st.write(
            "**Network Components in Failure Domain:**",
            failure_domain["network_component_count"]
        )

        st.write(
            "**Conclusion:**",
            failure_domain["conclusion"]
        )

        st.markdown("#### Component Sequence")

        sequence = failure_domain.get(
            "components_in_sequence", []
        )

        if sequence:

            st.write(" → ".join(sequence))

        # ----------------------------------------------------
        # INDEPENDENT EVIDENCE
        # ----------------------------------------------------

        st.divider()
        st.subheader("6. Independent Evidence Assessment")

        st.markdown("#### Evidence Scores")

        st.json(
            independent.get("scores", {})
        )

        st.markdown("#### Evidence Details")

        st.json(
            independent.get("evidence", {})
        )

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        st.divider()
        st.subheader("7. Investigation Validation")

        st.write(
            "**Execution Status:**",
            report["execution_status"]
        )

        st.write(
            "**Validation Passed:**",
            validation["valid"]
        )

        if validation.get("errors"):

            st.error("Validation errors detected.")

            for error in validation["errors"]:

                st.write(f"- {error}")

        else:

            st.success(
                "All structural validation checks passed."
            )

        if report.get("warnings"):

            st.warning("Investigation Warnings")

            for warning in report["warnings"]:

                st.write(f"- {warning}")

        else:

            st.success("No investigation warnings.")

        # ----------------------------------------------------
        # REMEDIATION RECOMMENDATIONS
        # ----------------------------------------------------

        st.divider()
        st.header("8. Remediation Recommendations")

        st.caption(
            "Runbook-based troubleshooting guidance generated "
            "from the final root-cause assessment."
        )

        if remediation["runbook_found"]:

            col1, col2 = st.columns(2)

            col1.metric(
                "Selected Runbook",
                remediation["runbook_id"]
            )

            col2.metric(
                "Recommended Component",
                remediation["recommended_component"]
            )

            st.markdown("### Troubleshooting Condition")

            st.info(
                remediation["condition"]
            )

            st.markdown("### Supporting Runbook Indicators")

            for indicator in remediation["indicators"]:

                st.write(f"- {indicator}")

            st.markdown("### Recommended Engineer Actions")

            for index, action in enumerate(
                remediation["recommended_actions"],
                start=1
            ):

                st.markdown(
                    f"**{index}.** {action}"
                )

            if remediation["requires_human_approval"]:

                st.warning(
                    "Human approval required. These are "
                    "recommendations only and must be reviewed "
                    "by an authorized network engineer."
                )

            else:

                st.info(
                    "Review the applicable operational approval "
                    "requirements before taking action."
                )

        else:

            st.error(
                "No matching troubleshooting runbook was found."
            )

            for action in remediation["recommended_actions"]:

                st.write(f"- {action}")

        st.write(
            "**Automatic Remediation Executed:**",
            remediation["automatic_remediation_executed"]
        )

        # ----------------------------------------------------
        # REMEDIATION SAFETY
        # ----------------------------------------------------

        st.divider()
        st.subheader("9. Remediation Safety")

        col1, col2 = st.columns(2)

        col1.metric(
            "Human Review Required",
            str(report["human_review_required"])
        )

        col2.metric(
            "Automatic Remediation Executed",
            str(report["automatic_remediation_executed"])
        )

        st.warning(
            "This system provides troubleshooting recommendations "
            "only. It does not automatically execute network "
            "configuration changes. An authorized network engineer "
            "must review and approve any remediation."
        )

        # ----------------------------------------------------
        # COMPLETE REPORT
        # ----------------------------------------------------

        with st.expander(
            "View Complete Investigation Report"
        ):

            st.json(report)

    except Exception as error:

        st.error(
            f"Investigation could not be displayed: {error}"
        )

        st.exception(error)

else:

    st.info(
        "Select an incident from the sidebar and click "
        "'Run AI Investigation' to start the multi-agent analysis."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Autonomous AI Network Troubleshooting System | "
    "Evidence-Based Root Cause Analysis | "
    "Runbook-Based Recommendations | "
    "Human Approval Required"
)
