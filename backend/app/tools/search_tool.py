from langchain_core.tools import tool

_search = None


def _get_search():
    global _search
    if _search is None:
        from langchain_community.tools import DuckDuckGoSearchRun

        _search = DuckDuckGoSearchRun()
    return _search


@tool
def web_search(query: str) -> str:
    """Search the web for current information."""
    try:
        return _get_search().run(query)
    except Exception as exc:
        return f"Search failed: {exc}"
