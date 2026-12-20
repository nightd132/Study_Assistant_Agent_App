from langchain_tavily import TavilySearch
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from src.study_assistant.rag import search_documents, vector_space

from dotenv import load_dotenv
load_dotenv()


web_search = TavilySearch(
    max_results=2,
    topic="general",
    search_depth="advanced"
)

@tool
def search_uploaded_document(query: str, config: RunnableConfig) -> str:
    """
    Search the uploaded documents for relevant information.
    """
    user_id = config["configurable"].get("user_id")
    results = search_documents(vector_space=vector_space,query=query, k=5, user_id=user_id)
    if not results:
        return "No relevant content found."
    return "\n\n".join(
        f"[{d.metadata['source']} p.{d.metadata['page']}]\n{d.page_content}"
        for d, _ in results
    )

tools = [web_search, search_uploaded_document]