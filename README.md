# QGIS AI
## ⚠️ Nota de Seguridad
Esta herramienta permite a la IA ejecutar código Python arbitrario en QGIS. Aunque es muy potente, revisa siempre los scripts si estás haciendo operaciones críticas.

Este proyecto permite conectar un modelo de Inteligencia Artificial (LLM) con una sesión activa de QGIS para controlarlo mediante lenguaje natural.

## 🏗️ Arquitectura

1.  **QGIS Bridge Plugin (`qgis_plugin/`)**: Servidor interno en QGIS.
2.  **MCP Server (`mcp_server/`)**: Traductor MCP.
3.  **Cliente de Chat (`client_app/`)**: Interfaz de terminal.

## 🚀 Instalación

### Prerrequisitos
- QGIS 3.0 o superior.
- Python 3 instalado.

### Paso 1: Instalar Dependencias
En la carpeta raíz del proyecto:

```powershell
pip install -r requirements.txt
```

### Paso 2: Instalar Plugin en QGIS
```powershell
python install_plugin.py
```

### Paso 3: Activar en QGIS
1.  Abre QGIS.
2.  Activa el plugin **"MCP Bridge"**.

## 💻 Cómo Usarlo

### 1. Configura tu API Key
En la carpeta raíz, crea un archivo `.env` (copia de `.env.example`):

```ini
# Copia .env.example a .env y añade tu clave
OPENROUTER_API_KEY=sk-or-v1-...
```

### 2. Inicia el Chat
Desde la carpeta raíz:

```powershell
python client_app/main.py
```

### 3. ¡Habla con QGIS!
*   "¿Qué capas vectoriales tengo abiertas?"
*   "Selecciona todos los edificios con un área mayor a 200m2"
