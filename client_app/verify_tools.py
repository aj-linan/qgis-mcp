import asyncio
import os
import sys
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from dotenv import load_dotenv

load_dotenv()

async def run_test():
    # Path to the MCP server script
    server_script = os.path.abspath(os.path.join(os.path.dirname(__file__), "../mcp_server/server.py"))
    python_exe = sys.executable

    print(f"Starting MCP Server: {python_exe} {server_script}")

    server_params = StdioServerParameters(
        command=python_exe,
        args=[server_script],
        env=os.environ.copy()
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            tools = await session.list_tools()
            print(f"\nConnected! Found tools: {[t.name for t in tools.tools]}")
            
            # 1. Test get_layers to find a valid layer name
            print("\n--- 1. Testing 'get_layers' to find a target layer ---")
            try:
                result = await session.call_tool("get_layers", arguments={})
                layers_json = result.content[0].text
                print(f"Layers: {layers_json}")
                layers = json.loads(layers_json).get('layers', [])
            except Exception as e:
                print(f"Failed to get layers: {e}")
                return

            if not layers:
                print("No layers found in QGIS. Cannot test get_fields/get_features.")
                return

            target_layer = layers[0]['name']
            print(f"Targeting layer: '{target_layer}'")

            # 2. Test get_fields
            print(f"\n--- 2. Testing 'get_fields' for '{target_layer}' ---")
            try:
                result = await session.call_tool("get_fields", arguments={'layer_name': target_layer})
                print(f"Fields Result: {result.content[0].text}")
            except Exception as e:
                print(f"Failed to get fields: {e}")

            # 3. Test get_features
            print(f"\n--- 3. Testing 'get_features' for '{target_layer}' ---")
            try:
                result = await session.call_tool("get_features", arguments={'layer_name': target_layer, 'limit': 2})
                print(f"Features Result: {result.content[0].text}")
            except Exception as e:
                print(f"Failed to get features: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(run_test())
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"\nError: {e}")
