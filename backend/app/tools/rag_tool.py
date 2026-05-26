from langchain_core.tools import tool

from app.services.rag_service import query_documents


def make_rag_tool(thread_id: str):
    @tool
    def document_search(question: str) -> str:
        """Search uploaded PDF documents for this conversation thread."""
        return query_documents(thread_id, question)

    return document_search
