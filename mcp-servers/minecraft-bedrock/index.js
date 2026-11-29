#!/usr/bin/env node
/**
 * Minecraft Bedrock MCP Server
 * 
 * Herramientas para interactuar con Minecraft Bedrock Edition:
 * - Leer content logs
 * - Monitorear errores en tiempo real
 * - Conectar al debugger de scripts
 * - Analizar problemas de addons
 */

const { Server } = require('@modelcontextprotocol/sdk/server/index.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} = require('@modelcontextprotocol/sdk/types.js');
const fs = require('fs');
const path = require('path');
const net = require('net');

// Configuración
const BEDROCK_LOGS_DIR = process.env.BEDROCK_LOGS_DIR || path.join(
  process.env.APPDATA || path.join(process.env.HOME, 'AppData', 'Roaming'),
  'Minecraft Bedrock',
  'logs'
);

const DEBUG_PORT = parseInt(process.env.BEDROCK_DEBUG_PORT || '19145', 10);
const DEBUG_HOST = process.env.BEDROCK_DEBUG_HOST || 'localhost';

// Encontrar el log más reciente
function getLatestLog() {
  try {
    const files = fs.readdirSync(BEDROCK_LOGS_DIR)
      .filter(f => f.startsWith('ContentLog') && f.endsWith('.txt'))
      .sort()
      .reverse();
    
    if (files.length === 0) return null;
    
    return path.join(BEDROCK_LOGS_DIR, files[0]);
  } catch (err) {
    return null;
  }
}

// Parsear una línea de log
function parseLogLine(line) {
  const raw = line.replace(/\r$/, '').trimEnd();
  if (!raw) return null;

  // Formato real observado en Windows: HH:MM:SS[Category][level]-message
  let match = raw.match(/^(\d{1,2}:\d{2}:\d{2})\[([^\]]+)\]\[([^\]]+)\]-(.*)$/);
  if (match) {
    return {
      timestamp: match[1],
      category: match[2],
      level: match[3],
      message: match[4].trim()
    };
  }

  // Formato alternativo: [timestamp] [level] [category] message
  match = raw.match(/^\[([^\]]+)\]\s+\[([^\]]+)\]\s+\[([^\]]+)\]\s+(.*)$/);
  if (match) {
    return {
      timestamp: match[1],
      level: match[2],
      category: match[3],
      message: match[4].trim()
    };
  }

  // Fallback: detectar nivel/categoría si aparecen en la línea
  const levelMatch = raw.match(/\[(error|warning|info|verbose|debug)\]/i);
  const catMatch = raw.match(/\[([A-Za-z][A-Za-z0-9 _-]*)\]/);
  if (!levelMatch) return null;
  return {
    timestamp: null,
    category: catMatch ? catMatch[1] : 'Unknown',
    level: levelMatch[1],
    message: raw
  };
}

// Analizar logs para problemas comunes
function analyzeLogs(content) {
  const lines = content.split('\n');
  const errors = [];
  const warnings = [];
  const issues = {
    texture: [],
    geometry: [],
    entity: [],
    animation: [],
    block: [],
    item: [],
    other: []
  };
  
  for (let i = 0; i < lines.length; i++) {
    const parsed = parseLogLine(lines[i]);
    if (!parsed) continue;
    
    const msg = parsed.message.toLowerCase();
    const level = String(parsed.level || '').toLowerCase();

    if (level === 'error') {
      errors.push({
        line: i + 1,
        ...parsed
      });
      
      // Categorizar el error
      if (msg.includes('texture') || msg.includes('material')) {
        issues.texture.push(parsed);
      } else if (msg.includes('geometry') || msg.includes('model')) {
        issues.geometry.push(parsed);
      } else if (msg.includes('entity')) {
        issues.entity.push(parsed);
      } else if (msg.includes('animation')) {
        issues.animation.push(parsed);
      } else if (msg.includes('block')) {
        issues.block.push(parsed);
      } else if (msg.includes('item')) {
        issues.item.push(parsed);
      } else {
        issues.other.push(parsed);
      }
    } else if (level === 'warning' || level === 'warn') {
      warnings.push({
        line: i + 1,
        ...parsed
      });
    }
  }
  
  return {
    totalErrors: errors.length,
    totalWarnings: warnings.length,
    errors: errors.slice(0, 50), // Limitar a 50 errores más recientes
    warnings: warnings.slice(0, 50),
    issuesByCategory: {
      texture: issues.texture.length,
      geometry: issues.geometry.length,
      entity: issues.entity.length,
      animation: issues.animation.length,
      block: issues.block.length,
      item: issues.item.length,
      other: issues.other.length
    }
  };
}

// Conectar al debugger
function connectToDebugger() {
  return new Promise((resolve, reject) => {
    const client = new net.Socket();
    let connected = false;
    
    client.connect(DEBUG_PORT, DEBUG_HOST, () => {
      connected = true;
      resolve({
        connected: true,
        port: DEBUG_PORT,
        host: DEBUG_HOST
      });
    });
    
    client.on('error', (err) => {
      if (!connected) {
        reject({
          connected: false,
          error: err.message,
          code: err.code
        });
      }
    });
    
    client.on('close', () => {
      if (!connected) {
        reject({
          connected: false,
          error: 'Connection closed'
        });
      }
    });
    
    // Timeout de 5 segundos
    setTimeout(() => {
      if (!connected) {
        client.destroy();
        reject({
          connected: false,
          error: 'Connection timeout'
        });
      }
    }, 5000);
  });
}

// Crear servidor MCP
const server = new Server({
  name: 'minecraft-bedrock-mcp',
  version: '1.0.0',
}, {
  capabilities: {
    tools: {},
  },
});

// Listar herramientas disponibles
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: 'read_latest_log',
        description: 'Lee el content log más reciente de Minecraft Bedrock',
        inputSchema: {
          type: 'object',
          properties: {
            lines: {
              type: 'number',
              description: 'Número de líneas a leer (default: 100)',
              default: 100
            }
          }
        }
      },
      {
        name: 'analyze_logs',
        description: 'Analiza el content log en busca de errores y warnings',
        inputSchema: {
          type: 'object',
          properties: {}
        }
      },
      {
        name: 'search_errors',
        description: 'Busca errores específicos en los logs',
        inputSchema: {
          type: 'object',
          properties: {
            pattern: {
              type: 'string',
              description: 'Patrón de búsqueda (regex)'
            },
            category: {
              type: 'string',
              description: 'Categoría a filtrar (texture, geometry, entity, animation, block, item)',
              enum: ['texture', 'geometry', 'entity', 'animation', 'block', 'item', 'all']
            }
          },
          required: ['pattern']
        }
      },
      {
        name: 'check_debugger',
        description: 'Verifica si el debugger de scripts está activo en el puerto configurado',
        inputSchema: {
          type: 'object',
          properties: {}
        }
      },
      {
        name: 'get_addon_info',
        description: 'Obtiene información sobre addons instalados',
        inputSchema: {
          type: 'object',
          properties: {
            addonName: {
              type: 'string',
              description: 'Nombre del addon a buscar'
            }
          }
        }
      },
      {
        name: 'tail_log',
        description: 'Lee las últimas N líneas del log (similar a tail -f)',
        inputSchema: {
          type: 'object',
          properties: {
            lines: {
              type: 'number',
              description: 'Número de líneas a leer (default: 50)',
              default: 50
            }
          }
        }
      }
    ]
  };
});

// Manejar llamadas a herramientas
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  
  try {
    switch (name) {
      case 'read_latest_log': {
        const logPath = getLatestLog();
        if (!logPath) {
          return {
            content: [{
              type: 'text',
              text: 'No se encontró ningún content log de Minecraft Bedrock'
            }]
          };
        }
        
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        const numLines = args.lines || 100;
        const recentLines = lines.slice(-numLines);
        
        return {
          content: [{
            type: 'text',
            text: `Log: ${path.basename(logPath)}\nÚltimas ${recentLines.length} líneas:\n\n${recentLines.join('\n')}`
          }]
        };
      }
      
      case 'analyze_logs': {
        const logPath = getLatestLog();
        if (!logPath) {
          return {
            content: [{
              type: 'text',
              text: 'No se encontró ningún content log de Minecraft Bedrock'
            }]
          };
        }
        
        const content = fs.readFileSync(logPath, 'utf-8');
        const analysis = analyzeLogs(content);
        
        let summary = `Análisis de: ${path.basename(logPath)}\n\n`;
        summary += `Total de errores: ${analysis.totalErrors}\n`;
        summary += `Total de warnings: ${analysis.totalWarnings}\n\n`;
        summary += `Errores por categoría:\n`;
        summary += `- Texturas/Materiales: ${analysis.issuesByCategory.texture}\n`;
        summary += `- Geometría/Modelos: ${analysis.issuesByCategory.geometry}\n`;
        summary += `- Entidades: ${analysis.issuesByCategory.entity}\n`;
        summary += `- Animaciones: ${analysis.issuesByCategory.animation}\n`;
        summary += `- Bloques: ${analysis.issuesByCategory.block}\n`;
        summary += `- Ítems: ${analysis.issuesByCategory.item}\n`;
        summary += `- Otros: ${analysis.issuesByCategory.other}\n\n`;
        
        if (analysis.errors.length > 0) {
          summary += `Errores recientes:\n`;
          for (const err of analysis.errors.slice(0, 10)) {
            summary += `[Línea ${err.line}] [${err.category}] ${err.message}\n`;
          }
        }
        
        return {
          content: [{
            type: 'text',
            text: summary
          }]
        };
      }
      
      case 'search_errors': {
        const logPath = getLatestLog();
        if (!logPath) {
          return {
            content: [{
              type: 'text',
              text: 'No se encontró ningún content log de Minecraft Bedrock'
            }]
          };
        }
        
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        const results = [];
        
        try {
          const regex = new RegExp(args.pattern, 'i');
          
          for (let i = 0; i < lines.length; i++) {
            const parsed = parseLogLine(lines[i]);
            if (!parsed) continue;
            
            if (regex.test(parsed.message)) {
              if (args.category && args.category !== 'all') {
                const msg = parsed.message.toLowerCase();
                if (!msg.includes(args.category)) continue;
              }
              
              results.push({
                line: i + 1,
                ...parsed
              });
            }
          }
        } catch (err) {
          return {
            content: [{
              type: 'text',
              text: `Error en el patrón regex: ${err.message}`
            }]
          };
        }
        
        let output = `Búsqueda de "${args.pattern}" en ${path.basename(logPath)}\n`;
        output += `Coincidencias: ${results.length}\n\n`;
        
        for (const result of results.slice(0, 50)) {
          output += `[Línea ${result.line}] [${result.level}] [${result.category}] ${result.message}\n`;
        }
        
        return {
          content: [{
            type: 'text',
            text: output
          }]
        };
      }
      
      case 'check_debugger': {
        try {
          const result = await connectToDebugger();
          return {
            content: [{
              type: 'text',
              text: `✓ Debugger activo en ${result.host}:${result.port}`
            }]
          };
        } catch (err) {
          return {
            content: [{
              type: 'text',
              text: `✗ Debugger no disponible: ${err.error}\n\nPara activar el debugger en Minecraft Bedrock:\n1. Abre un mundo con cheats habilitados\n2. Ejecuta: /script debugger listen ${DEBUG_PORT}\n3. Verifica que el puerto ${DEBUG_PORT} esté abierto`
            }]
          };
        }
      }
      
      case 'get_addon_info': {
        const logPath = getLatestLog();
        if (!logPath) {
          return {
            content: [{
              type: 'text',
              text: 'No se encontró ningún content log de Minecraft Bedrock'
            }]
          };
        }
        
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        const addonMentions = [];
        
        const searchPattern = args.addonName.toLowerCase();
        
        for (let i = 0; i < lines.length; i++) {
          if (lines[i].toLowerCase().includes(searchPattern)) {
            const parsed = parseLogLine(lines[i]);
            if (parsed) {
              addonMentions.push({
                line: i + 1,
                ...parsed
              });
            }
          }
        }
        
        let output = `Menciones de "${args.addonName}" en ${path.basename(logPath)}:\n`;
        output += `Total: ${addonMentions.length}\n\n`;
        
        for (const mention of addonMentions.slice(0, 20)) {
          output += `[Línea ${mention.line}] [${mention.level}] [${mention.category}] ${mention.message}\n`;
        }
        
        return {
          content: [{
            type: 'text',
            text: output
          }]
        };
      }
      
      case 'tail_log': {
        const logPath = getLatestLog();
        if (!logPath) {
          return {
            content: [{
              type: 'text',
              text: 'No se encontró ningún content log de Minecraft Bedrock'
            }]
          };
        }
        
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        const numLines = args.lines || 50;
        const recentLines = lines.slice(-numLines);
        
        // Solo mostrar errores y warnings
        const importantLines = recentLines.filter(line => {
          const lower = line.toLowerCase();
          return lower.includes('error') || lower.includes('warn') || lower.includes('fail');
        });
        
        let output = `Últimas líneas importantes de ${path.basename(logPath)}:\n\n`;
        output += importantLines.length > 0 
          ? importantLines.join('\n')
          : 'No hay errores o warnings recientes';
        
        return {
          content: [{
            type: 'text',
            text: output
          }]
        };
      }
      
      default:
        return {
          content: [{
            type: 'text',
            text: `Herramienta desconocida: ${name}`
          }],
          isError: true
        };
    }
  } catch (err) {
    return {
      content: [{
        type: 'text',
        text: `Error: ${err.message}`
      }],
      isError: true
    };
  }
});

// Iniciar servidor
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('Minecraft Bedrock MCP Server running on stdio');
}

main().catch((error) => {
  console.error('Fatal error:', error);
  process.exit(1);
});
