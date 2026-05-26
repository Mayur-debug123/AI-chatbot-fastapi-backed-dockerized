from langgraph.graph import END, StateGraph

from app.db.checkpoint import checkpointer
from app.graph.nodes import agent_node, should_continue, tools_node
from app.graph.state import ChatState


def build_graph():
    workflow = StateGraph(ChatState)
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tools_node)
    workflow.set_entry_point("agent")
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {"tools": "tools", "end": END},
    )
    workflow.add_edge("tools", "agent")
    return workflow.compile(checkpointer=checkpointer)


chatbot = build_graph()
