# QGIS MCP Server

Este proyecto permite conectar un Asistente de IA con una sesión activa de QGIS utilizando el [Model Context Protocol (MCP)](https://modelcontextprotocol.io).

Puedes usarlo de dos formas:
1.  **Cliente CLI (Recomendado)**: Una aplicación de chat incluida que usa tu propia API Key (OpenAI/OpenRouter).
2.  **Claude Desktop**: Conectándolo como un servidor MCP estándar.

## 🏗️ Arquitectura

El sistema funciona con tres componentes clave:

1.  **QGIS Bridge Plugin (`qgis_plugin/`)**:
    *   Plugin instalado dentro de QGIS.
    *   Levanta un servidor local en puerto `12345`.
    *   Ejecuta las órdenes en el entorno de QGIS.

2.  **MCP Server (`mcp_server/`)**:
    *   Script intermedio que traduce el protocolo MCP a peticiones para el plugin.

3.  **App Cliente (`client_app/`)**:
    *   Interfaz de chat en terminal.
    *   Se conecta a modelos como GPT-4o, Claude 3.5 Sonnet o Gemini Flash.

## 🚀 Instalación

### Prerrequisitos
- QGIS 3.0 o superior.
- Python 3.

### Paso 1: Dependencias
En tu entorno virtual, instala las librerías necesarias:

```powershell
pip install -r mcp_server/requirements.txt
pip install -r client_app/requirements.txt
```

### Paso 2: Instalar Plugin en QGIS
Ejecuta el script instalador:

```powershell
python install_plugin.py
```

### Paso 3: Activar en QGIS
1.  Abre QGIS.
2.  Ve a **Plugins** > **Manage and Install Plugins...**
3.  En **Installed**, activa **MCP Bridge**.

## 💻 Uso con Cliente CLI (Python)

Esta es la forma más rápida de empezar.

1.  **Configura tu API Key**:
    *   Ve a la carpeta `client_app`.
    *   Crea un archivo `.env` (puedes copiar `.env.example`).
    *   Añade tu clave: `OPENROUTER_API_KEY=sk-...` o `OPENAI_API_KEY=sk-...`.

2.  **Ejecuta el chat**:
    Desde la carpeta raíz del proyecto:
    ```powershell
    python client_app/main.py
    ```

3.  **Comandos de ejemplo**:
    *   "Lista las capas vectoriales"
    *   "Haz un buffer de 50 metros a la capa 'Ríos'"
    *   "Exporta la capa activa a GeoJSON"

## 🤖 Uso con Claude Desktop

Añade esto a tu configuración de Claude (`%APPDATA%\Claude\claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "qgis": {
      "command": "ruta/al/python.exe",
      "args": [
        "c:/Users/Ordenador Lenovo/Documents/geodata/qgis-mcp/mcp_server/server.py"
      ]
    }
  }
}
```

## ⚠️ Nota de Seguridad
La herramienta permite ejecutar código Python arbitrario en QGIS. Úsala con precaución.
