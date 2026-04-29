# Partha Singha
# pip install python-dotenv

from langchain.tools import tool
from typing import Dict, Any
from ddgs import DDGS
from web_request import extract_text_with_trafilatura
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain.messages import HumanMessage
from langchain_ollama import ChatOllama

@tool
def quick_web_search(query: str) -> Dict[str, Any]:
    """Perform a quick web search for information"""
    return DDGS().text(query, max_results=5)


@tool
def deep_web_search(query: str) -> Dict[str, Any]:
    """Perform a deep web search for information"""
    text_response_list = []
    # backend: auto, html, lite. Defaults to auto.
    search_results = DDGS().text(query, backend="bing", max_results=5)
    for item in search_results:
        text_response = extract_text_with_trafilatura(item['href'])
        text_response_list.append(text_response)
    response = {
        "query": query,
        "results": text_response_list
    }
    return response


system_prompt = """You are market research assistant. The user will give you a topic to search for. 
You can perform quick web research or deep web search based on the user's query.
For deep research, provide a detailed summary of the information you find, including key insights and relevant data and source link. 
For quick research, provide a concise summary of the most relevant information.
Using {tool_list}, search the web for information related to the topic.
Return the search results to the user.""".format(tool_list="{quick_web_search, deep_web_search}")
agent = create_agent(
    model=ChatOllama(model="llama3.2:3b", temperature=0),
    tools=[quick_web_search, deep_web_search],
    system_prompt=system_prompt,
    checkpointer=InMemorySaver()
)


if __name__ == "__main__":
    # quick_result = quick_web_search.invoke("WTI crude price today?")
    # deep_result = deep_web_search.invoke("WTI crude price today?")
    # print(deep_result)
    config = {"configurable": {"thread_id": "1"}}

    response = agent.invoke(
        {"messages": [HumanMessage(content="do a deep search for stock price of pepsico today?")]},
        config
    )

    print(response['messages'][-1].content)
