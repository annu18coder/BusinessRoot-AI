
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from agents.data_analyst import run_data_analyst
from agents.visualization_agent import run_visualization_agent
from agents.insight_validator import validate_insights


class BusinessState(TypedDict):
    profile: dict
    question: str
    analysis: dict
    visualization: dict
    validation: dict


def analyst_node(state: BusinessState):
    result = run_data_analyst(
        state["profile"],
        state["question"]
    )
    return {"analysis": result}


def visualizer_node(state: BusinessState):
    result = run_visualization_agent(
        state["profile"],
        state["question"],
        state["analysis"]
    )
    return {"visualization": result}


def validator_node(state: BusinessState):
    result = validate_insights(
        state["profile"],
        state["analysis"]
    )
    return {"validation": result}


def build_business_workflow():
    graph = StateGraph(BusinessState)

    graph.add_node("analyst", analyst_node)
    graph.add_node("visualizer", visualizer_node)
    graph.add_node("validator", validator_node)

    graph.add_edge(START, "analyst")
    graph.add_edge("analyst", "visualizer")
    graph.add_edge("visualizer", "validator")
    graph.add_edge("validator", END)

    return graph.compile()


business_workflow = build_business_workflow()
