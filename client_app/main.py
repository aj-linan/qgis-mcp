import asyncio
import os
import sys
import json

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import AsyncOpenAI

# Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openrouter")
API_KEY = os.getenv("OPENROUTER_API_KEY") if LLM_PROVIDER == "openrouter" else os.getenv("OPENAI_API_KEY")
BASE_URL = "https://openrouter.ai/api/v1" if LLM_PROVIDER == "openrouter" else None
MODEL = os.getenv("LLM_MODEL", "google/gemma-3-27b-it:free")

if not API_KEY:
    print("Error: API Key not found. Please set OPENROUTER_API_KEY or OPENAI_API_KEY in .env")
    sys.exit(1)

# Initialize OpenAI Client
client = AsyncOpenAI(api_key=API_KEY, base_url=BASE_URL)

async def run_chat_loop():
    # Path to the MCP server script
    # Assuming we run this from the project root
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
            
            # List available tools
            tools = await session.list_tools()
            print(f"\nConnected to QGIS Bridge! Found {len(tools.tools)} tools.")
            for tool in tools.tools:
                print(f" - {tool.name}: {tool.description.splitlines()[0]}")
            
            # Prepare tools for OpenAI format
            llm_tools = [{
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.inputSchema
                }
            } for t in tools.tools]

            messages = [
                {"role": "system", "content": "You are a helpful GIS assistant. You have access to a QGIS session via tools. Use them to answer user questions."}
            ]

            print("\n--- Chat Started (type 'quit' to exit) ---")
            
            while True:
                user_input = input("\nYou: ")
                if user_input.lower() in ['quit', 'exit']:
                    break
                
                messages.append({"role": "user", "content": user_input})

                # First call to LLM
                try:
                    extra_headers = {}
                    if LLM_PROVIDER == "openrouter":
                        extra_headers = {
                            "HTTP-Referer": "https://localhost:12345", 
                            "X-Title": "QGIS-MCP-Client"
                        }

                    response = await client.chat.completions.create(
                        model=MODEL,
                        messages=messages,
                        tools=llm_tools,
                        extra_headers=extra_headers
                    )

                    response_message = response.choices[0].message
                    messages.append(response_message)

                    if response_message.tool_calls:
                        print(f" -> Tool Call: {response_message.tool_calls[0].function.name}")
                        
                        for tool_call in response_message.tool_calls:
                            func_name = tool_call.function.name
                            try:
                                func_args = json.loads(tool_call.function.arguments)
                            except json.JSONDecodeError as e:
                                print(f"Error parsing arguments for {func_name}: {e}")
                                # Try to salvage if it's a simple string that didn't get quoted? 
                                # For now, just pass empty dict or fail gracefully
                                tool_result = f"Error: The arguments provided for {func_name} were not valid JSON. Arguments: {tool_call.function.arguments}"
                                messages.append({
                                    "role": "tool",
                                    "tool_call_id": tool_call.id,
                                    "content": tool_result
                                })
                                continue

                            print(f"    Args: {func_args}")
                            
                            # Execute tool on MCP Server
                            try:
                                result = await session.call_tool(func_name, arguments=func_args)
                                tool_result = result.content[0].text
                            except Exception as e:
                                tool_result = f"Error executing tool: {str(e)}"
                                
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": tool_result
                            })
                        
                        # Second call to LLM with results
                        try:
                            final_response = await client.chat.completions.create(
                                model=MODEL,
                                messages=messages,
                                extra_headers=extra_headers
                            )
                            
                            if final_response.choices and final_response.choices[0].message.content:
                                final_text = final_response.choices[0].message.content
                                print(f"AI: {final_text}")
                                messages.append({"role": "assistant", "content": final_text})
                            else:
                                print("AI: [No response content]")
                        except Exception as inner_e:
                             print(f"Error getting final response: {inner_e}")
                    
                    else:
                        content = response_message.content
                        if content:
                            print(f"AI: {content}")
                        else:
                            print("AI: [Received empty message]")

                except Exception as e:
                    print(f"LLM API Error: {str(e)}")

if __name__ == "__main__":
    try:
        asyncio.run(run_chat_loop())
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"\nError: {e}")
