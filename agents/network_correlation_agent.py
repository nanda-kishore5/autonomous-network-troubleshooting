
from collections import defaultdict, deque

import pandas as pd

from core.data_loader import load_incident_data


class NetworkCorrelationAgent:
    """
    Agent 2: Network Correlation Agent

    Responsibilities:
    1. Analyze the chronological order of alarms.
    2. Map affected components to network topology.
    3. Identify relationships between network components.
    4. Detect temporally and topologically correlated alarms.
    5. Identify possible common network failure domains.

    This agent identifies correlations, not proven causation.
    """

    def __init__(self):
        self.max_time_gap_minutes = 20

        # Maps network component names to topology node IDs.
        self.component_mapping = {
            "5G Core": "CORE-001",
            "Transport Router": "RTR-001",
            "Fiber Backhaul": "FBR-001",
            "RAN Aggregation": "RAN-AGG-001",
        }

    # --------------------------------------------------
    # 1. BUILD NETWORK GRAPH
    # --------------------------------------------------

    def build_network_graph(self, topology):

        graph = defaultdict(list)

        for link in topology["links"]:

            source = link["source"]
            target = link["target"]

            # Undirected graph: investigate connectivity
            # in either direction.
            graph[source].append(target)
            graph[target].append(source)

        return graph

    # --------------------------------------------------
    # 2. MAP COMPONENT TO TOPOLOGY NODE
    # --------------------------------------------------

    def get_topology_node(self, component, affected_sites):

        if component in self.component_mapping:
            return self.component_mapping[component]

        if component == "5G RAN":

            sites = str(affected_sites).split(",")

            if sites and sites[0].strip():
                return sites[0].strip()

        return None

    # --------------------------------------------------
    # 3. FIND SHORTEST TOPOLOGY PATH
    # --------------------------------------------------

    def find_topology_path(self, graph, start, end):

        if not start or not end:
            return []

        if start not in graph or end not in graph:
            return []

        queue = deque([[start]])

        visited = {start}

        while queue:

            path = queue.popleft()

            current = path[-1]

            if current == end:
                return path

            for neighbor in graph[current]:

                if neighbor not in visited:

                    visited.add(neighbor)

                    queue.append(path + [neighbor])

        return []

    # --------------------------------------------------
    # 4. ANALYZE ALARM TIMING
    # --------------------------------------------------

    def analyze_alarm_timing(self, alarms):

        alarms = alarms.copy()

        alarms["timestamp"] = pd.to_datetime(
            alarms["timestamp"]
        )

        alarms = alarms.sort_values("timestamp")

        timeline = []

        for _, row in alarms.iterrows():

            timeline.append({
                "timestamp": row["timestamp"].isoformat(),
                "component": row["component"],
                "alarm": row["alarm_name"],
                "severity": row["severity"],
                "affected_sites": row["affected_sites"],
            })

        first_event = timeline[0]

        first_time = pd.to_datetime(
            first_event["timestamp"]
        )

        for event in timeline:

            event_time = pd.to_datetime(
                event["timestamp"]
            )

            event["minutes_from_first_alarm"] = round(
                (event_time - first_time).total_seconds() / 60,
                2
            )

        return timeline

    # --------------------------------------------------
    # 5. CORRELATE ALARM PAIRS
    # --------------------------------------------------

    def correlate_alarms(self, alarms, graph):

        alarms = alarms.copy()

        alarms["timestamp"] = pd.to_datetime(
            alarms["timestamp"]
        )

        alarms = alarms.sort_values("timestamp")

        records = alarms.to_dict("records")

        correlations = []

        for i in range(len(records)):

            for j in range(i + 1, len(records)):

                first = records[i]
                second = records[j]

                time_gap = (
                    second["timestamp"] - first["timestamp"]
                ).total_seconds() / 60

                if time_gap < 0:
                    continue

                if time_gap > self.max_time_gap_minutes:
                    continue

                first_node = self.get_topology_node(
                    first["component"],
                    first["affected_sites"]
                )

                second_node = self.get_topology_node(
                    second["component"],
                    second["affected_sites"]
                )

                path = self.find_topology_path(
                    graph,
                    first_node,
                    second_node
                )

                connected = bool(path)

                correlations.append({

                    "first_component": first["component"],

                    "first_alarm": first["alarm_name"],

                    "second_component": second["component"],

                    "second_alarm": second["alarm_name"],

                    "time_gap_minutes": round(time_gap, 2),

                    "topology_connected": connected,

                    "topology_path": path,

                    "correlation_type": (
                        "Temporal + Topological"
                        if connected
                        else "Temporal Only"
                    ),

                })

        return correlations

    # --------------------------------------------------
    # 6. IDENTIFY COMMON FAILURE DOMAIN
    # --------------------------------------------------

    def identify_common_failure_domain(self, timeline):

        component_sequence = []

        for event in timeline:

            component = event["component"]

            if (
                not component_sequence
                or component_sequence[-1] != component
            ):
                component_sequence.append(component)

        network_components = [
            component
            for component in component_sequence
            if component in self.component_mapping
            or component == "5G RAN"
        ]

        if len(network_components) >= 3:

            conclusion = (
                "Multiple network components reported "
                "abnormalities in a short time window. "
                "A shared network failure domain should "
                "be investigated."
            )

            strength = "Strong"

        elif len(network_components) == 2:

            conclusion = (
                "Two network components reported "
                "temporally related abnormalities. "
                "A shared failure is possible."
            )

            strength = "Moderate"

        else:

            conclusion = (
                "Insufficient network component correlation "
                "to establish a shared failure domain."
            )

            strength = "Weak"

        return {
            "components_in_sequence": component_sequence,
            "network_component_count": len(network_components),
            "correlation_strength": strength,
            "conclusion": conclusion,
        }

    # --------------------------------------------------
    # 7. RUN INVESTIGATION
    # --------------------------------------------------

    def analyze(self, incident_id):

        data = load_incident_data(incident_id)

        alarms = data["alarms"]

        topology = data["topology"]

        graph = self.build_network_graph(topology)

        timeline = self.analyze_alarm_timing(alarms)

        correlations = self.correlate_alarms(
            alarms,
            graph
        )

        failure_domain = (
            self.identify_common_failure_domain(timeline)
        )

        connected_pairs = [
            item
            for item in correlations
            if item["topology_connected"]
        ]

        result = {

            "incident_id": incident_id,

            "agent": "Network Correlation Agent",

            "total_alarm_events": len(alarms),

            "alarm_timeline": timeline,

            "total_alarm_correlations": len(correlations),

            "topologically_connected_pairs": len(
                connected_pairs
            ),

            "correlated_alarm_pairs": correlations,

            "common_failure_domain": failure_domain,

            "investigation_status": "Completed",

        }

        return result


# --------------------------------------------------
# EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    agent = NetworkCorrelationAgent()

    result = agent.analyze("INC-1024")

    print("\n========================================")
    print("       NETWORK CORRELATION AGENT")
    print("========================================")

    print("Incident:", result["incident_id"])

    print(
        "Total alarm events:",
        result["total_alarm_events"]
    )

    print(
        "Total alarm correlations:",
        result["total_alarm_correlations"]
    )

    print(
        "Topologically connected pairs:",
        result["topologically_connected_pairs"]
    )

    print("\nCOMMON FAILURE DOMAIN")

    print(
        result["common_failure_domain"]["conclusion"]
    )

    print(
        "Correlation strength:",
        result["common_failure_domain"]["correlation_strength"]
    )

    print("\nCORRELATED ALARM PAIRS")

    for item in result["correlated_alarm_pairs"]:

        print(
            item["first_component"],
            "->",
            item["second_component"],
            "| Time gap:",
            item["time_gap_minutes"],
            "minutes",
            "|",
            item["correlation_type"],
        )

        if item["topology_path"]:

            print(
                "Topology path:",
                " -> ".join(item["topology_path"])
            )

    print("\nNetwork correlation investigation completed!")
