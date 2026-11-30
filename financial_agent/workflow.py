
from langgraph.graph import StateGraph, END

from financial_agent.state import AgentState
from financial_agent.planner import planner_node
from financial_agent.nodes import AgentNodes

from financial_agent.config import (
    AGENT_RECURSION_LIMIT
)


# ==================================
# 1. CONDITIONAL ROUTING
# ==================================

def route_from_planner(state):

    routes = {
        "RETRIEVE": "retrieve",
        "CALCULATE": "calculate",
        "REPORT": "report",
        "FINISH": END
    }

    return routes[state["next_action"]]


# ==================================
# 2. BUILD AGENT
# ==================================

def build_agent(retriever, financial_tables):

    nodes = AgentNodes(
        retriever,
        financial_tables
    )

    builder = StateGraph(AgentState)

    builder.add_node(
        "planner",
        planner_node
    )

    builder.add_node(
        "retrieve",
        nodes.retrieve_node
    )

    builder.add_node(
        "calculate",
        nodes.calculate_node
    )

    builder.add_node(
        "report",
        nodes.report_node
    )

    builder.set_entry_point("planner")

    builder.add_conditional_edges(
        "planner",
        route_from_planner,
        {
            "retrieve": "retrieve",
            "calculate": "calculate",
            "report": "report",
            END: END
        }
    )

    for node in (
        "retrieve",
        "calculate",
        "report"
    ):

        builder.add_edge(
            node,
            "planner"
        )

    return builder.compile()


# ==================================
# 3. EXECUTE AGENT
# ==================================

def run_agent(agent, question):

    if not isinstance(question, str):
        raise TypeError(
            "Question must be a string"
        )

    if not question.strip():
        raise ValueError(
            "Question cannot be empty"
        )

    initial_state = {
        "question": question,
        "steps_done": []
    }

    return agent.invoke(
        initial_state,
        config={
            "recursion_limit": AGENT_RECURSION_LIMIT
        }
    )
