# Minecraft Bedrock MCP Server

Servidor MCP (Model Context Protocol) para interactuar con Minecraft Bedrock Edition y facilitar el debugging de addons convertidos con BabelCraft.

## Características

- **Lectura de Content Logs**: Accede a los logs de Minecraft Bedrock (`%APPDATA%\Minecraft Bedrock\logs\ContentLog*.txt`) para identificar errores
- **Análisis Automático**: Detecta y categoriza errores/warnings comunes (texturas, geometría, entidades, animaciones, bloques, ítems)
- **Búsqueda Avanzada**: Busca patrones específicos en los logs con expresiones regulares
- **Verificación de Debugger**: Comprueba si hay un listener TCP en el puerto de depuración de scripts (útil como chequeo rápido de `/script debugger listen`)
- **Información de Addons**: Obtiene menciones de addons específicos en los logs

> **Alcance:** este MCP es para *content logs* y verificación básica de puerto. **No** implementa el protocolo del Script Debugger de Bedrock (breakpoints, step, inspección de variables). Para depuración de scripts usa la extensión **Minecraft Bedrock Debugger** de Mojang en VS Code; si quieres exponer esa sesión a un agente vía MCP, una opción genérica es **microsoft/DebugMCP** (controla el depurador activo de VS Code).

## Instalación

```bash
cd mcp-servers/minecraft-bedrock
npm install
```

## Configuración en OpenCode

Agrega esta configuración a tu archivo de configuración de MCP:

```json
{
  "mcpServers": {
    "minecraft-bedrock": {
      "command": "node",
      "args": ["mcp-servers/minecraft-bedrock/index.js"],
      "cwd": "C:\\Users\\PC\\Documents\\Proyecto predeterminado\\BabelCraft",
      "env": {
        "APPDATA": "C:\\Users\\PC\\AppData\\Roaming",
        "BEDROCK_DEBUG_PORT": "19145"
      }
    }
  }
}
```

Variables opcionales: `BEDROCK_LOGS_DIR`, `BEDROCK_DEBUG_HOST`, `BEDROCK_DEBUG_PORT`.

## Herramientas Disponibles

### 1. `read_latest_log`
Lee el content log más reciente de Minecraft Bedrock.

**Parámetros:**
- `lines` (number, opcional): Número de líneas a leer (default: 100)

**Ejemplo:**
```
read_latest_log(lines=50)
```

### 2. `analyze_logs`
Analiza el content log en busca de errores y warnings, categorizándolos por tipo.

**Parámetros:** Ninguno

**Ejemplo:**
```
analyze_logs()
```

### 3. `search_errors`
Busca errores específicos en los logs usando expresiones regulares.

**Parámetros:**
- `pattern` (string, requerido): Patrón de búsqueda (regex)
- `category` (string, opcional): Categoría a filtrar (texture, geometry, entity, animation, block, item, all)

**Ejemplo:**
```
search_errors(pattern="cobblemon", category="texture")
```

### 4. `check_debugger`
Verifica si hay un listener TCP en el host/puerto configurado para el script debugger (por defecto `localhost:19145`).

**Parámetros:** Ninguno

**Notas:**
- Es una comprobación de conectividad/puerto, no una sesión de depuración completa.
- El puerto real depende del comando usado en el juego (ej. `/script debugger listen 19145`). El puerto por defecto del debugger de Bedrock suele ser `19144`.

### 5. `get_addon_info`
Obtiene información sobre un addon específico buscando sus menciones en los logs.

**Parámetros:**
- `addonName` (string, requerido): Nombre del addon a buscar

**Ejemplo:**
```
get_addon_info(addonName="cobbleverse")
```

### 6. `tail_log`
Lee las últimas líneas del log, filtrando solo errores y warnings.

**Parámetros:**
- `lines` (number, opcional): Número de líneas a revisar (default: 50)

**Ejemplo:**
```
tail_log(lines=100)
```

## Activar el Script Debugger en Minecraft Bedrock

Para depuración de scripts (JavaScript/TypeScript de behavior packs):

1. Abre un mundo en Minecraft Bedrock con cheats habilitados y el behavior pack con scripts
2. Ejecuta en el juego:
   ```
   /script debugger listen 19145
   ```
   (o `19144` si usas el puerto por defecto)
3. Conecta desde VS Code con la extensión **Minecraft Bedrock Debugger** (`mojang-studios.minecraft-debugger`) usando `type: "minecraft-js"`, `request: "attach"`, `mode: "connect"` y el mismo puerto
4. `check_debugger` de este MCP solo confirma si el puerto está escuchando/conectable

## Proyectos MCP relacionados (existentes)

- **microsoft/DebugMCP**: MCP server para controlar el depurador activo de VS Code (breakpoints, step, variables, call stack). Puede ser útil si ya tienes VS Code conectado a Minecraft con la extensión de Mojang; no es un cliente directo del protocolo de script debugger de Bedrock.
- **MCPs de control de Minecraft vía RCON/WebSocket/bots** (ej. para Java RCON o bridges con WebSocket/script API): son para comandos/estado del mundo/logs, no para depuración paso a paso del script debugger de Bedrock.
- A la fecha no se identificó un MCP público ampliamente establecido que implemente directamente el protocolo de `/script debugger listen` de Bedrock; este repositorio incluye un MCP enfocado en content logs para apoyar el flujo de BabelCraft.

## Categorías de Errores Detectadas

El servidor categoriza automáticamente los errores en:

- **Texture**: Problemas con texturas y materiales (Invalid or incomplete texture list, missing texture, etc.)
- **Geometry**: Errores de geometría/modelos (bounds, invalid geometry, etc.)
- **Entity**: Problemas con entidades (missing entity, invalid entity, etc.)
- **Animation**: Errores de animaciones (missing animation, invalid animation, etc.)
- **Block**: Problemas con bloques (invalid block, missing block, etc.)
- **Item**: Errores con ítems (missing item, invalid item, etc.)
- **Other**: Otros errores no categorizados

## Ubicación de Logs

El servidor busca logs en:
```
%APPDATA%\Minecraft Bedrock\logs\
```

Normalmente:
```
C:\Users\<Usuario>\AppData\Roaming\Minecraft Bedrock\logs\
```

## Integración con BabelCraft

Este MCP server está diseñado para trabajar con BabelCraft:

1. Convierte un mod/pack con BabelCraft
2. Instala el addon en Minecraft Bedrock
3. Usa `analyze_logs` para identificar problemas
4. Usa `search_errors` para encontrar errores específicos
5. Itera en la conversión basándote en los errores encontrados

## Ejemplo de Flujo de Trabajo

```
1. analyze_logs()  # Ver resumen de errores
2. search_errors(pattern="cobblemon", category="texture")  # Buscar errores de texturas
3. search_errors(pattern="geometry", category="all")  # Buscar errores de geometría
4. Corregir problemas en BabelCraft
5. Reconstruir addon
6. Repetir
```

## Desarrollo

Para extender el servidor:

1. Agrega nuevas herramientas en `server.setRequestHandler(ListToolsRequestSchema, ...)`
2. Implementa la lógica en `server.setRequestHandler(CallToolRequestSchema, ...)`
3. Documenta la nueva herramienta en este README

## Licencia

MIT
