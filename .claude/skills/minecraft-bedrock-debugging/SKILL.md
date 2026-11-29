# Skill: Minecraft Bedrock Debugging

## Propósito

Este skill proporciona herramientas y conocimiento especializado para debuggear addons de Minecraft Bedrock convertidos con BabelCraft, utilizando logs del juego y análisis automatizado.

## Contexto

Cuando se convierten mods de Java a addons de Bedrock, pueden surgir problemas de compatibilidad que solo se detectan al cargar el addon en el juego. Minecraft Bedrock genera content logs que registran errores y warnings sobre:
- Texturas faltantes o inválidas
- Geometrías con errores de bounds
- Entidades con problemas
- Animaciones incorrectas
- Bloques con configuraciones inválidas
- Ítems mal configurados

## Uso del MCP Server

### 1. Análisis Inicial de Logs

```
analyze_logs()
```

Este comando proporciona un resumen completo de todos los errores y warnings en el content log más reciente, categorizados por tipo.

### 2. Búsqueda Específica de Errores

Para buscar errores relacionados con texturas:
```
search_errors(pattern="texture|material", category="texture")
```

Para buscar errores de geometría:
```
search_errors(pattern="geometry|bounds", category="geometry")
```

Para buscar todos los errores de un addon específico:
```
search_errors(pattern="cobblemon")
```

### 3. Monitoreo en Tiempo Real

```
tail_log(lines=100)
```

Muestra solo errores y warnings recientes, útil para iteraciones rápidas.

### 4. Verificación del puerto de Script Debugger

```
check_debugger()
```

Comprueba si hay un listener TCP en el puerto configurado (por defecto `19145` en esta configuración). Esto es útil como chequeo rápido tras `/script debugger listen 19145`, pero **no** es una sesión de depuración de scripts.

**Capacidades reales del script debugger de Bedrock (`/script debugger listen/connect`):**
- Depuración de scripts JS/TS de behavior packs (breakpoints, step in/over/out, pausa, inspección de variables/call stack, evaluación) vía clientes compatibles, principalmente la extensión **Minecraft Bedrock Debugger** (`mojang-studios.minecraft-debugger`) en VS Code.
- Puerto por defecto habitual: `19144`; puedes usar otro (ej. `19145`) si lo indicas en el comando y en la configuración del cliente.
- No reemplaza al **Content Log**: los errores de recursos/JSON/modelos/texturas/bloques/entidades/animaciones siguen apareciendo en los content logs y son el foco principal del MCP `minecraft-bedrock`.

**MCPs/proyectos relacionados:**
- `microsoft/DebugMCP`: MCP genérico para controlar el depurador activo de VS Code; puede complementar si VS Code ya está adjunto a Minecraft con la extensión de Mojang.
- No se identificó un MCP público ampliamente establecido que hable directamente el protocolo nativo del script debugger de Bedrock; este MCP cubre content logs y verificación de puerto.

## Patrones Comunes de Errores y Soluciones

### Error: "Invalid or incomplete texture list"

**Causa:** Los materiales de un bloque referencian texturas que no están registradas en `terrain_texture.json`.

**Solución:**
1. Verificar que todas las texturas referenciadas en `blocks/*.json` estén en `textures/terrain_texture.json`
2. Asegurar que los nombres coincidan exactamente (case-sensitive)
3. Verificar que los archivos PNG existan en las rutas correctas

### Error: "MaterialInstances can't mix and match opaque and transparent materials"

**Causa:** Un bloque tiene múltiples materiales con diferentes `render_method` (opaque vs alpha_test/blend).

**Solución:**
1. Todos los materiales de un bloque deben usar el mismo `render_method`
2. Si el bloque tiene transparencia, todos los materiales deben ser `alpha_test` o `blend`
3. Si no tiene transparencia, todos deben ser `opaque`

### Error: "Total length of parts for schematic on axis y is greater than 1 + 14/16ths"

**Causa:** La geometría del bloque excede los límites permitidos (mayor a 30 píxeles de altura).

**Solución:**
1. Ajustar el modelo para que quepa en los bounds de un bloque (16x16x16 píxeles)
2. Si es necesario, usar geometría custom en lugar de bloque
3. Reducir la altura del modelo

### Error: "contains X boxes outside the error bounds"

**Causa:** Partes de la geometría del bloque están fuera de los bounds permitidos (-0.875 a 1.875 en cada eje).

**Solución:**
1. Revisar las coordenadas de los cubos en la geometría
2. Asegurar que todos los elementos estén dentro de los bounds del bloque
3. Considerar usar una entidad en lugar de un bloque si el modelo es muy grande

### Error: "can't find animation"

**Causa:** Una entidad referencia animaciones que no existen o no están correctamente definidas.

**Solución:**
1. Verificar que el archivo de animaciones exista en `animations/`
2. Asegurar que los nombres de las animaciones coincidan
3. Verificar que las animaciones estén correctamente formateadas (formato Bedrock, no GeckoLib)

## Flujo de Trabajo Recomendado

1. **Conversión inicial:**
   ```bash
   py convert_cobbleverse.py
   ```

2. **Instalar addon en Minecraft Bedrock**

3. **Analizar logs:**
   ```
   analyze_logs()
   ```

4. **Priorizar errores por categoría:**
   - Texturas (crítico - afecta visualización)
   - Geometría (crítico - puede causar crashes)
   - Entidades (importante - afecta gameplay)
   - Animaciones (menos crítico - solo visual)

5. **Buscar errores específicos:**
   ```
   search_errors(pattern="cobblemon", category="texture")
   ```

6. **Corregir en BabelCraft:**
   - Ajustar converters correspondientes
   - Ejecutar tests: `py -m pytest tests/ -x -v`

7. **Reconstruir y repetir**

## Herramientas Adicionales

### Verificación de Debugger

Para debugging avanzado de scripts:
1. En Minecraft: `/script debugger listen 19145`
2. Verificar con: `check_debugger()`
3. Conectar desde VS Code con la extensión de Minecraft Debugger

### Análisis de Addons Específicos

Para analizar errores de un addon específico:
```
get_addon_info(addonName="cobbleverse")
```

### Lectura de Logs Completos

Para leer el log completo:
```
read_latest_log(lines=1000)
```

## Integración con BabelCraft

El MCP server complementa las herramientas de BabelCraft:

1. **REPORT.md** (BabelCraft): Errores estáticos detectados en conversión
2. **Content Logs** (MCP): Errores runtime detectados en el juego
3. **Iteración**: Usar ambos para cobertura completa

## Configuración de OpenCode

Agregar a `.opencode/mcp.json`:
```json
{
  "mcpServers": {
    "minecraft-bedrock": {
      "command": "node",
      "args": ["mcp-servers/minecraft-bedrock/index.js"],
      "cwd": "C:\\Users\\PC\\Documents\\Proyecto predeterminado\\BabelCraft",
      "env": {
        "APPDATA": "C:\\Users\\PC\\AppData\\Roaming"
      }
    }
  }
}
```

## Ejemplos de Uso

### Ejemplo 1: Debugging inicial de addon

```
# 1. Analizar todos los errores
analyze_logs()

# 2. Buscar errores de texturas del addon
search_errors(pattern="cobblemon", category="texture")

# 3. Buscar errores de geometría
search_errors(pattern="bounds|geometry", category="geometry")

# 4. Ver últimas líneas del log
tail_log(lines=50)
```

### Ejemplo 2: Iteración rápida

```
# 1. Ver solo errores recientes
tail_log(lines=20)

# 2. Buscar un error específico
search_errors(pattern="apricorn_planks")

# 3. Corregir y reconstruir
# (editar BabelCraft, reconstruir addon)

# 4. Verificar mejora
tail_log(lines=20)
```

## Notas Importantes

1. **Logs se regeneran**: Minecraft crea un nuevo log cada vez que se inicia el juego
2. **Content Log debe estar habilitado**: En Settings > Creator > Content Log
3. **Errores vs Warnings**: Los errores pueden causar que el addon no cargue; los warnings son problemas menores
4. **Iteración rápida**: Usar `tail_log` para ciclos rápidos de corrección
5. **Cobertura completa**: Combinar REPORT.md (BabelCraft) con content logs (MCP)

## Troubleshooting

### MCP Server no encuentra logs
- Verificar que `APPDATA` esté configurado correctamente
- Asegurar que Minecraft Bedrock haya generado al menos un log
- Verificar permisos de lectura en la carpeta de logs

### Debugger no se conecta
- Verificar que el puerto 19145 esté abierto
- Asegurar que cheats estén habilitados en el mundo
- Verificar que el comando `/script debugger listen 19145` se ejecutó

### Errores no aparecen en logs
- Habilitar Content Log en Settings > Creator
- Recargar el addon (desactivar y reactivar)
- Reiniciar Minecraft para forzar recarga
