import requests
import json
import os

QGIS_API_URL = os.environ.get("QGIS_API_URL", "http://localhost:12345")

def _qgis_request(endpoint, method='GET', data=None):
    """Helper to communicate with QGIS Plugin"""
    try:
        url = f"{QGIS_API_URL}/{endpoint}"
        if method == 'GET':
            response = requests.get(url, timeout=30)
        else:
            response = requests.post(url, json=data if data else {}, data=data if isinstance(data, str) else None, timeout=30)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"error": "Could not connect to QGIS. Is QGIS running and the MCP Bridge plugin enabled?"}
    except Exception as e:
        return {"error": str(e)}

def get_layers() -> str:
    """
    List all layers in the current QGIS project.
    Returns a list of layers with ID, name, and type.
    """
    result = _qgis_request("layers")
    return json.dumps(result, indent=2)

def get_project_info() -> str:
    """
    Get information about the current QGIS project (CRS, title, filename).
    """
    result = _qgis_request("project_info")
    return json.dumps(result, indent=2)

def get_fields(layer_name: str) -> str:
    """
    Get the list of fields (columns) for a specific layer.
    """
    # Use params for GET request
    result = _qgis_request(f"fields?layer_name={layer_name}", method='GET')
    return json.dumps(result, indent=2)

def get_features(layer_name: str, limit: int = 5) -> str:
    """
    Get the first N features (rows) from a layer's attribute table.
    Useful for understanding data structure.
    """
    result = _qgis_request(f"features?layer_name={layer_name}&limit={limit}", method='GET')
    return json.dumps(result, indent=2)


def run_qgis_script(code: str) -> str:
    """
    Run a Python script inside the QGIS environment.
    The script has access to 'iface' and 'QgsProject'.
    'project' variable is also available (alias for QgsProject.instance()).
    
    Standard output is captured and returned.
    
    Example:
    print(iface.mainWindow().windowTitle())
    layer = QgsProject.instance().mapLayersByName('mylayer')[0]
    print(layer.featureCount())
    """
    # Simply send the raw string as body to the custom endpoint
    try:
        url = f"{QGIS_API_URL}/run_script"
        response = requests.post(url, data=code, timeout=30)
        response.raise_for_status()
        return json.dumps(response.json(), indent=2)
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to QGIS. Is QGIS running and the MCP Bridge plugin enabled?"
    except Exception as e:
        return f"Error executing script: {str(e)}"
