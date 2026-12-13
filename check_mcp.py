import asyncio
import os
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_pg_readonly.py"],
        env=dict(os.environ),
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("MCP Tools:", [t.name for t in tools.tools])
            result = await session.call_tool("get_dessert_by_id", {"dessert_id": 7})
            print("MCP Result (ID=7):", result.content[0].text)

if __name__ == "__main__":
    asyncio.run(main())