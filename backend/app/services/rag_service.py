from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS

from app.core.config import OPENAI_API_KEY

_vector_stores: dict[str, FAISS] = {}


def _get_embeddings():
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is required for RAG")
    return OpenAIEmbeddings(api_key=OPENAI_API_KEY)


def build_vector_store(thread_id: str, file_path: Path) -> FAISS:
    loader = PyPDFLoader(str(file_path))
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    chunks = splitter.split_documents(documents)
    for doc in chunks:
        doc.metadata["thread_id"] = thread_id

    if thread_id in _vector_stores:
        store = _vector_stores[thread_id]
        store.add_documents(chunks)
    else:
        store = FAISS.from_documents(chunks, _get_embeddings())
        _vector_stores[thread_id] = store
    return store


def query_documents(thread_id: str, question: str, k: int = 4) -> str:
    store = _vector_stores.get(thread_id)
    if not store:
        return "No documents indexed for this conversation."
    docs = store.similarity_search(question, k=k)
    if not docs:
        return "No relevant context found in uploaded PDFs."
    return "\n\n".join(doc.page_content for doc in docs)


def has_documents(thread_id: str) -> bool:
    return thread_id in _vector_stores
