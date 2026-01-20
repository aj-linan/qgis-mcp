# QGIS AI Assistant (MCP)

## ⚠️ Security Note
This tool allows the AI to execute arbitrary Python code within QGIS. While powerful, always review the scripts if you are performing critical operations.

This project connects an AI model (LLM) with an active QGIS session to control it using natural language.

## Architecture
1.  **QGIS Plugin (`qgis_plugin/`)**: Runs inside QGIS. Acts as a bridge, listening for HTTP requests on port `12345` and executing QGIS API commands on the main thread.
2.  **MCP Server (`mcp_server/`)**: An intermediary server that translates MCP (Model Context Protocol) commands into HTTP requests for the plugin.
3.  **Client (`client_app/`)**: A terminal chat application that connects to the MCP server and an LLM (OpenAI/OpenRouter).

## Installation

### 1. Prerequisites
*   QGIS installed and running.
*   Python 3.10+ installed.
*   A QGIS project open.

### 2. Install the QGIS Plugin
Run the installer script to copy `qgis_plugin` to your QGIS configuration folder:
```bash
python install_plugin.py
```
*   Restart QGIS.
*   Go to **Plugins > Manage and Install Plugins > Installed** and make sure "MCP Bridge" is checked.
*   You should see "MCP Bridge Plugin Initialized" in the QGIS Python Console.

### 3. Configure the Environment
The project uses a SINGLE `.env` file in the root.
1.  Copy the example:
    ```bash
    cp .env.example .env
    ```
2.  Edit `.env` with your keys:
    ```ini
    LLM_PROVIDER=openrouter  # or openai
    OPENROUTER_API_KEY=sk-or-v1-...
    # LLM_MODEL=google/gemini-2.0-flash-exp:free
    ```

### 4. Install Python Dependencies
```bash
pip install -r requirements.txt
```

## Usage

### Run the Chat Client
Open a terminal in the project root:
```bash
python client_app/main.py
```

Chat with the AI! 
*   *"List the layers"*
*   *"What is the CRS of the project?"*
*   *"What fields does the layer 'buildings' have?"*
*   *"Show me the first 5 features of 'roads'"*
*   *"Select features in layer 'buildings' with area > 500"*

## 🔧 Troubleshooting

### Error 404: "No endpoints found matching your data policy"
If you are using a free OpenRouter model (e.g., `gemini-2.0-flash-exp:free`) and get this error, it is because free models require you to allow input/output storage.
1. Go to [OpenRouter Privacy Settings](https://openrouter.ai/settings/privacy).
2. Enable **"Allow inputs and outputs to be stored for model improvement"**.
3. Run the client again.
