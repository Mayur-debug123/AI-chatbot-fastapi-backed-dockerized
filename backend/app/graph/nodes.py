from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.prebuilt import ToolNode

from app.core.llm import get_llm
from app.graph.state import ChatState
from app.services.rag_service import has_documents
from app.tools.calculator_tool import calculator
from app.tools.search_tool import web_search
from app.tools.stock_tool import stock_price
from app.tools.rag_tool import make_rag_tool


SYSTEM_PROMPT = """You are a helpful AI assistant with access to tools.
Use calculator for math, web_search for current events, stock_price for tickers.
When PDFs are uploaded for this thread, use document_search for document questions.
Be concise and accurate."""


def build_tools(thread_id: str):
    tools = [calculator, web_search, stock_price]
    if has_documents(thread_id):
        tools.append(make_rag_tool(thread_id))
    return tools


def agent_node(state: ChatState):
    thread_id = state.get("thread_id", "")
    tools = build_tools(thread_id)
    llm = get_llm().bind_tools(tools)
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


def should_continue(state: ChatState) -> str:
    last = state["messages"][-1]
    if getattr(last, "tool_calls", None):
        return "tools"
    return "end"


def create_tool_node(thread_id: str):
    return ToolNode(build_tools(thread_id))


def tools_node(state: ChatState):
    thread_id = state.get("thread_id", "")
    node = create_tool_node(thread_id)
    return node.invoke(state)
