from langchain_mcp_adapters.client import MultiServerMCPClient
import asyncio
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from langchain.messages import HumanMessage


async def main():
    client = MultiServerMCPClient(
        {
            "time": {
                "transport": "stdio",
                "command": "uvx",
                "args": [
                    "mcp-server-time",
                    "--local-timezone=America/New_York"
                ]
            },
            "playwright": {
                "command": "npx",
                "args": ["@playwright/mcp@latest"]
            }
        }
    )

    tools = await client.get_tools()
    
    agent = create_agent(model=ChatOllama(model="llama3.2:3b", temperature=0), tools=tools)
    
    question = HumanMessage(content="navigate to 'https://mcp.so/server/playwright-mcp/microsoft?tab=tools' and tell me the list of tools?")

    response = await agent.ainvoke(
        {"messages": [question]}
    )
    print(response['messages'][-1].content)
    
if __name__ == "__main__":
    asyncio.run(main())
