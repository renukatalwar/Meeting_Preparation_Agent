from langgraph.graph import StateGraph

from agent.state import AgentState

from agent.nodes import research_node

builder = StateGraph(AgentState)

builder.add_node(
    "research",
    research_node
)

builder.set_entry_point(
    "research"
)

builder.set_finish_point(
    "research"
)

graph = builder.compile()