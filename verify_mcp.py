import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import InitializeRequest, ClientCapabilities

async def run():
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "notebooklm_mcp.server"],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List tools
            tools = await session.list_tools()
            print(f"Total Tools: {len(tools.tools)}")
            
            notebook_create_found = False
            list_tool_name = None
            
            print("Available Tools:")
            for tool in tools.tools:
                print(f"- {tool.name}")
                if "notebook" in tool.name.lower() and "create" in tool.name.lower():
                    notebook_create_found = True
                if "notebook" in tool.name.lower() and "list" in tool.name.lower():
                    list_tool_name = tool.name

            if len(tools.tools) >= 32:
                print("SUCCESS: >= 32 tools found")
            else:
                print(f"FAILURE: Only {len(tools.tools)} tools found")
            
            if notebook_create_found:
                print("SUCCESS: Create notebook tool found")
            else:
                print("FAILURE: Create notebook tool NOT found")

            if list_tool_name:
                print(f"\nFunctional Test ({list_tool_name}):")
                try:
                    result = await session.call_tool(list_tool_name, arguments={})
                    for content in result.content:
                        if content.type == "text":
                            print(content.text[:500] + "..." if len(content.text) > 500 else content.text)
                except Exception as e:
                    print(f"\nFunctional Test FAILED: {e}")
            else:
                print("\nFAILURE: Could not find a tool to list notebooks")

if __name__ == "__main__":
    # check for mcp package
    try:
        import mcp
        asyncio.run(run())
    except ImportError:
        print("Installing mcp python package for verification script...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "mcp"])
        import mcp
        asyncio.run(run())
