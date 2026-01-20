import os
import shutil
import sys
from pathlib import Path

# Common paths for QGIS profiles
# Windows: %APPDATA%\QGIS\QGIS3\profiles\default\python\plugins
appdata = os.environ.get('APPDATA')
if not appdata:
    print("Could not find APPDATA environment variable.")
    sys.exit(1)

qgis_plugins_dir = Path(appdata) / "QGIS" / "QGIS3" / "profiles" / "default" / "python" / "plugins"

if not qgis_plugins_dir.exists():
    print(f"QGIS plugins directory not found at: {qgis_plugins_dir}")
    print("Please verify your QGIS installation/profile.")
    # Attempt to create if it's just missing
    # qgis_plugins_dir.mkdir(parents=True, exist_ok=True) 
    # Use caution creating recursively if major paths are missing
else:
    print(f"Found QGIS plugins dir: {qgis_plugins_dir}")

target_dir = qgis_plugins_dir / "mcp_bridge"
source_dir = Path("c:/Users/Ordenador Lenovo/Documents/geodata/qgis-mcp/qgis_plugin")

print(f"Installing plugin from {source_dir} to {target_dir}")

if target_dir.exists():
    print("Removing existing plugin version...")
    shutil.rmtree(target_dir)

try:
    shutil.copytree(source_dir, target_dir)
    print("Success! Plugin installed.")
    print("Please restart QGIS and enable 'MCP Bridge' in the Plugin Manager.")
except Exception as e:
    print(f"Error installing plugin: {e}")
