# How to Add a New Tool to QGIS MCP

Adding a new capability to the AI assistant involves 3 main steps. You need to tell the **Plugin** how to do it in QGIS, tell the **Server** how to call it, and register it.

## 1. Update the QGIS Plugin (`qgis_plugin/`)

First, the plugin running inside QGIS must know how to execute the command.

### A. Add Logic to `main.py`
In `qgis_plugin/main.py`, simplify the `poll_queue` method to handle your new command key.

```python
elif command == 'my_new_tool':
    # Extract arguments
    layer_name = data.get('layer_name')
    
    # Do QGIS stuff
    # ... logic ...
    
    # Return result
    result_container['result'] = {'status': 'success', 'data': ...}
```

### B. Add Route to `network_server.py`
In `qgis_plugin/network_server.py`, add a new HTTP endpoint.

For **Read-Only** tools (like getting info), use `do_GET`:
```python
elif path == '/my_new_tool':
    # Extract query param: /my_new_tool?layer_name=foo
    layer_name = query.get('layer_name', [None])[0]
    self._handle_request('my_new_tool', {'layer_name': layer_name})
```

For **Action** tools (like editing), use `do_POST`:
```python
elif self.path == '/my_action_tool':
    # ... read body logic ...
```

**⚠️ Important**: After modifying the plugin, run `python install_plugin.py` and restart QGIS.

## 2. Implement the Tool (`mcp_server/tools.py`)

Now create the Python function that the AI will see.

In `mcp_server/tools.py`:
```python
def my_new_tool(layer_name: str) -> str:
    """
    Description of what this tool does. The AI reads this docstring!
    """
    # Send request to the endpoint you created in step 1B
    # Use GET for reading data
    result = _qgis_request(f"my_new_tool?layer_name={layer_name}", method='GET')
    return json.dumps(result, indent=2)
```

## 3. Register the Tool in the Server (`mcp_server/server.py`)

Finally, tell the MCP server to expose this tool to the client.

In `mcp_server/server.py`:

```python
from tools import ..., my_new_tool  # Import it

# Register it
mcp.tool()(my_new_tool)
```

---
**Done!** Restart the client (`python client_app/main.py`) and the AI will now see your new tool.
