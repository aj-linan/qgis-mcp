from fastmcp import FastMCP
from tools import get_layers, get_project_info, run_qgis_script, get_fields, get_features

# Define the MCP server
mcp = FastMCP("QGIS Bridge")

# Register tools manually
mcp.tool()(get_layers)
mcp.tool()(get_project_info)
mcp.tool()(get_project_info)
mcp.tool()(get_fields)
mcp.tool()(get_features)
mcp.tool()(run_qgis_script)

if __name__ == "__main__":
    mcp.run()
