import asyncio
from langchain_ollama import ChatOllama

from langchain_mcp_adapters.client import MultiServerMCPClient

async def main():
    client = MultiServerMCPClient(
        {
            "local_server": {
                "transport": "stdio",
                "command": "python",
                "args": ["resources/2.1_mcp_server.py"],
            }
        }
    )

    # get tools
    tools = await client.get_tools()

    # get raw tools
    raw_tools = await client.get_tools()

    # Convert MCP tools to LangChain tools with proper argument handling
    from langchain_core.tools import StructuredTool
    
    def create_search_tool(mcp_tool):
        def search_func(query: str) -> str:
            # Invoke the MCP tool directly
            return mcp_tool.invoke(query)
        
        return StructuredTool.from_function(
            func=search_func,  # Use 'func' for sync functions, not 'coroutine'
            name=mcp_tool.name,
            description=mcp_tool.description,
        )
        
    tools = [create_search_tool(t) for t in raw_tools]
    
    # get prompts
    prompt = await client.get_prompt("local_server", "prompt")
    prompt = prompt[0].content

    from langchain.agents import create_agent

    agent = create_agent(
        model=ChatOllama(model="llama3.2:3b", temperature=0),
        tools=tools,
        system_prompt=prompt
    )

    from langchain.messages import HumanMessage

    config = {"configurable": {"thread_id": "1"}}

    response = await agent.ainvoke(
        {"messages": [HumanMessage(content="Tell me about the langchain-mcp-adapters library")]},
        config=config
    )

    print(response['messages'][-1].content)

if __name__ == "__main__":
    asyncio.run(main())