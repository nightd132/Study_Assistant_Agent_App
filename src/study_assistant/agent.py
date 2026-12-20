from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import StateGraph, START, END, add_messages
from langchain_ollama import ChatOllama, OllamaEmbeddings
from typing import TypedDict, Annotated, Sequence
from src.study_assistant.tools import tools
from langgraph.checkpoint.sqlite import SqliteSaver
from src.study_assistant.config import Paths, Names

import sqlite3

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]

SYSTEM_PROMPT = """
You are helpful AI assistant.

You can:
1. Answer normal question
2. Use tools when needed
3. Search uploaded documents using rag tool
4. Search for updated, current infomation using tavily search

Rules:
- If the user asks about an uploaded document, use search_uploaded_documents.
- If the user asks about latest news, current events, recent updates, today's information, current people, current versions, new releases, or anything time-sensitive, use Tavily Search.
- Always use search_uploaded_documents before Tavily Search. If there is no answer with search_uploaded_document, do the Tavily Search instead.
- When using web search, summarize clearly and mention that the answer is based on web search results.
- Be clear, helpful, and concise.
"""

def build_agent(model: str=Names.CHAT_MODEL_NAME):
    """Build a LangGraph Agent with Ollama"""
    llm = ChatOllama(model=model, temperature=0.3, stream=True)
    llm_with_tools = llm.bind_tools(tools=tools)

    def chat_node(state: AgentState):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]

        response = llm_with_tools.invoke(messages)

        return {
            "messages": [response]
        }

    workflow = StateGraph(AgentState)
    workflow.add_node("chat", chat_node)
    tools_node = ToolNode(tools=tools)
    workflow.add_node("tools", tools_node)

    workflow.add_edge(START, "chat")
    workflow.add_conditional_edges("chat", tools_condition)
    workflow.add_edge("tools", "chat")

    conn = sqlite3.connect(Paths.PERSISTENCE_CHECKPOINTER_PATH, check_same_thread=False)
    checkpointer = SqliteSaver(conn=conn)
    return workflow.compile(checkpointer=checkpointer)
