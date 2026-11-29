#!/usr/bin/env node
/**
 * MCP Server para debugging iterativo de Minecraft Bedrock.
 * Permite analizar logs, verificar errores y recargar el addon.
 */

const { Server } = require('@modelcontextprotocol/sdk/server/index.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const { CallToolRequestSchema, ListToolsRequestSchema } = require('@modelcontextprotocol/sdk/types.js');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const LOGS_DIR = process.env.APPDATA + '\\Minecraft Bedrock\\logs';
const WORKSPACE = 'C:\\Users\\PC\\Documents\\Proyecto predeterminado\\BabelCraft';

const server = new Server({
  name: 'minecraft-iterative-debug',
  version: '1.0.0',
});

// Herramienta: Obtener el último content log
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: 'get_latest_log',
      description: 'Obtiene el contenido del último content log de Minecraft',
      inputSchema: {
        type: 'object',
        properties: {},
      },
    },
    {
      name: 'analyze_errors',
      description: 'Analiza errores en el último log filtrados por patrón',
      inputSchema: {
        type: 'object',
        properties: {
          pattern: { type: 'string', description: 'Patrón de búsqueda (regex)' },
          category: { type: 'string', description: 'Categoría: texture, geometry, entity, animation, block, item' },
        },
      },
    },
    {
      name: 'check_entity',
      description: 'Busca errores específicos de una entidad',
      inputSchema: {
        type: 'object',
        properties: {
          entity_name: { type: 'string', description: 'Nombre de la entidad (ej: charizard, abra)' },
        },
      },
    },
    {
      name: 'get_error_summary',
      description: 'Obtiene un resumen de todos los errores por categoría',
      inputSchema: {
        type: 'object',
        properties: {},
      },
    },
    {
      name: 'check_render_controller',
      description: 'Verifica el contenido del render controller',
      inputSchema: {
        type: 'object',
        properties: {},
      },
    },
  ],
}));

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case 'get_latest_log': {
        const files = fs.readdirSync(LOGS_DIR)
          .filter(f => f.startsWith('ContentLog') && f.endsWith('.txt'))
          .sort()
          .reverse();
        
        if (files.length === 0) {
          return { content: [{ type: 'text', text: 'No se encontró ningún content log' }] };
        }
        
        const logPath = path.join(LOGS_DIR, files[0]);
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        const lastLines = lines.slice(-200).join('\n');
        
        return {
          content: [{
            type: 'text',
            text: `Archivo: ${files[0]}\n\nÚltimas 200 líneas:\n\n${lastLines}`
          }]
        };
      }

      case 'analyze_errors': {
        const files = fs.readdirSync(LOGS_DIR)
          .filter(f => f.startsWith('ContentLog') && f.endsWith('.txt'))
          .sort()
          .reverse();
        
        if (files.length === 0) {
          return { content: [{ type: 'text', text: 'No se encontró ningún content log' }] };
        }
        
        const logPath = path.join(LOGS_DIR, files[0]);
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        
        let pattern = args.pattern || '.*';
        const regex = new RegExp(pattern, 'i');
        
        const matches = [];
        for (const line of lines) {
          if (args.category) {
            const catPattern = new RegExp(`\\[${args.category}\\]`, 'i');
            if (!catPattern.test(line)) continue;
          }
          if (regex.test(line)) {
            matches.push(line);
          }
        }
        
        return {
          content: [{
            type: 'text',
            text: `Encontrados ${matches.length} errores con patrón "${pattern}"${args.category ? ` en categoría ${args.category}` : ''}\n\n${matches.slice(0, 50).join('\n')}`
          }]
        };
      }

      case 'check_entity': {
        const files = fs.readdirSync(LOGS_DIR)
          .filter(f => f.startsWith('ContentLog') && f.endsWith('.txt'))
          .sort()
          .reverse();
        
        if (files.length === 0) {
          return { content: [{ type: 'text', text: 'No se encontró ningún content log' }] };
        }
        
        const logPath = path.join(LOGS_DIR, files[0]);
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        
        const entityPattern = new RegExp(args.entity_name, 'i');
        const matches = [];
        
        for (const line of lines) {
          if (entityPattern.test(line) && (line.includes('error') || line.includes('Error'))) {
            matches.push(line);
          }
        }
        
        return {
          content: [{
            type: 'text',
            text: `Errores encontrados para "${args.entity_name}": ${matches.length}\n\n${matches.slice(0, 30).join('\n')}`
          }]
        };
      }

      case 'get_error_summary': {
        const files = fs.readdirSync(LOGS_DIR)
          .filter(f => f.startsWith('ContentLog') && f.endsWith('.txt'))
          .sort()
          .reverse();
        
        if (files.length === 0) {
          return { content: [{ type: 'text', text: 'No se encontró ningún content log' }] };
        }
        
        const logPath = path.join(LOGS_DIR, files[0]);
        const content = fs.readFileSync(logPath, 'utf-8');
        const lines = content.split('\n');
        
        const categories = {
          Molang: 0,
          Geometry: 0,
          Recipes: 0,
          Item: 0,
          Animation: 0,
          Components: 0,
          Blocks: 0,
          Rendering: 0,
          Other: 0
        };
        
        let totalErrors = 0;
        
        for (const line of lines) {
          if (line.includes('error') || line.includes('Error')) {
            totalErrors++;
            for (const cat of Object.keys(categories)) {
              if (line.includes(`[${cat}]`)) {
                categories[cat]++;
                break;
              }
            }
          }
        }
        
        let summary = `Total de errores: ${totalErrors}\n\nResumen por categoría:\n`;
        for (const [cat, count] of Object.entries(categories).sort((a, b) => b[1] - a[1])) {
          if (count > 0) {
            summary += `${cat}: ${count}\n`;
          }
        }
        
        return { content: [{ type: 'text', text: summary }] };
      }

      case 'check_render_controller': {
        const rcPath = path.join(WORKSPACE, 'out', 'cobbleverse_converted', 'RP_cobbleverse', 'render_controllers', 'cobblemon_entity.render_controllers.json');
        
        if (!fs.existsSync(rcPath)) {
          return { content: [{ type: 'text', text: `No se encontró el archivo: ${rcPath}` }] };
        }
        
        const content = fs.readFileSync(rcPath, 'utf-8');
        const data = JSON.parse(content);
        
        return {
          content: [{
            type: 'text',
            text: `Render Controller:\n\n${JSON.stringify(data, null, 2)}`
          }]
        };
      }

      default:
        return { content: [{ type: 'text', text: `Herramienta desconocida: ${name}` }], isError: true };
    }
  } catch (error) {
    return { content: [{ type: 'text', text: `Error: ${error.message}` }], isError: true };
  }
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('MCP Server: Minecraft Iterative Debug');
}

main().catch(console.error);
