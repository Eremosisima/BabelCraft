#!/usr/bin/env node
/**
 * MCP Server: conecta al script debugger de Minecraft Bedrock.
 * 
 * Uso: Minecraft ejecuta /script debugger listen 19145
 *      Este server se conecta en modo connect
 */

const { Server } = require('@modelcontextprotocol/sdk/server/index.js');
const { StdioServerTransport } = require('@modelcontextprotocol/sdk/server/stdio.js');
const {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} = require('@modelcontextprotocol/sdk/types.js');
const { spawn } = require('child_process');
const net = require('net');

const DEBUG_PORT = parseInt(process.env.BEDROCK_DEBUG_PORT || '19145', 10);
const DEBUG_HOST = process.env.BEDROCK_DEBUG_HOST || '127.0.0.1';

let dapProcess = null;
let dapConnected = false;

// Iniciar adaptador DAP en modo connect
function startDapAdapter() {
  if (dapProcess) {
    console.error('[mcp] DAP adapter ya corriendo');
    return;
  }

  const adapterPath = require('path').resolve(__dirname, '../tools/minecraft-debugger-standalone/dist/adapter.js');
  
  dapProcess = spawn(process.execPath, [adapterPath], {
    stdio: ['pipe', 'pipe', 'pipe'],
    cwd: require('path').dirname(adapterPath),
  });

  let seq = 1;
  const pending = new Map();
  let buffer = '';

  function sendMessage(msg) {
    const json = JSON.stringify(msg);
    const header = `Content-Length: ${Buffer.byteLength(json, 'utf8')}\r\n\r\n`;
    dapProcess.stdin.write(header + json);
  }

  function sendRequest(command, args = {}) {
    return new Promise((resolve, reject) => {
      const req = { seq: seq++, type: 'request', command, arguments: args };
      pending.set(req.seq, { command, resolve, reject });
      sendMessage(req);
    });
  }

  dapProcess.stdout.on('data', (chunk) => {
    buffer += chunk.toString();
    
    while (true) {
      const headerEnd = buffer.indexOf('\r\n\r\n');
      if (headerEnd === -1) break;
      
      const header = buffer.substring(0, headerEnd);
      const match = header.match(/Content-Length:\s*(\d+)/i);
      if (!match) {
        buffer = buffer.substring(headerEnd + 4);
        continue;
      }
      
      const length = parseInt(match[1], 10);
      const total = headerEnd + 4 + length;
      
      if (buffer.length < total) break;
      
      const body = buffer.substring(headerEnd + 4, total);
      buffer = buffer.substring(total);
      
      try {
        const msg = JSON.parse(body);
        handleMessage(msg);
      } catch (e) {
        console.error('[dap] Error parseando mensaje:', e.message);
      }
    }
  });

  dapProcess.stderr.on('data', (data) => {
    console.error('[dap stderr]', data.toString());
  });

  dapProcess.on('exit', (code) => {
    console.error(`[dap] Adapter terminó con código ${code}`);
    dapProcess = null;
    dapConnected = false;
  });

  async function handleMessage(msg) {
    if (msg.type === 'response') {
      const p = pending.get(msg.request_seq);
      if (p) {
        pending.delete(msg.request_seq);
        if (msg.success) {
          p.resolve(msg);
        } else {
          p.reject(new Error(msg.message || 'Error'));
        }
      }
    } else if (msg.type === 'event') {
      console.error(`[dap event] ${msg.event}:`, JSON.stringify(msg.body || {}));
      
      if (msg.event === 'initialized') {
        dapConnected = true;
        console.error('[dap] Conectado y listo');
        try {
          await sendRequest('configurationDone');
        } catch (e) {
          console.error('[dap] configurationDone falló:', e.message);
        }
      }
    }
  }

  // Inicializar y conectar
  (async () => {
    try {
      await sendRequest('initialize', {
        clientID: 'babelcraft-mcp',
        clientName: 'BabelCraft MCP',
        adapterID: 'minecraft-js',
        pathFormat: 'path',
        linesStartAt1: true,
        columnsStartAt1: true,
        supportsVariableType: true,
        supportsVariablePaging: true,
        supportsRunInTerminalRequest: false,
      });
      
      await sendRequest('attach', {
        type: 'minecraft-js',
        request: 'attach',
        name: 'Connect to Minecraft',
        mode: 'connect',
        host: DEBUG_HOST,
        port: DEBUG_PORT,
        localRoot: process.cwd(),
      });
      
      console.error(`[dap] Intentando conectar a ${DEBUG_HOST}:${DEBUG_PORT}...`);
    } catch (e) {
      console.error('[dap] Error inicializando:', e.message);
      dapProcess.kill();
      dapProcess = null;
    }
  })();

  return { sendMessage, sendRequest };
}

// Verificar si el puerto está escuchando
function checkPort() {
  return new Promise((resolve) => {
    const client = new net.Socket();
    client.connect(DEBUG_PORT, DEBUG_HOST, () => {
      client.destroy();
      resolve(true);
    });
    client.on('error', () => {
      resolve(false);
    });
    setTimeout(() => {
      client.destroy();
      resolve(false);
    }, 2000);
  });
}

// Servidor MCP
const server = new Server(
  {
    name: 'minecraft-debug-connect',
    version: '1.0.0',
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: 'check_debug_port',
        description: 'Verifica si Minecraft está escuchando en el puerto de debug',
        inputSchema: {
          type: 'object',
          properties: {},
        },
      },
      {
        name: 'connect_to_debugger',
        description: 'Conecta al script debugger de Minecraft',
        inputSchema: {
          type: 'object',
          properties: {},
        },
      },
      {
        name: 'disconnect_from_debugger',
        description: 'Desconecta del script debugger',
        inputSchema: {
          type: 'object',
          properties: {},
        },
      },
      {
        name: 'execute_command',
        description: 'Ejecuta un comando de Minecraft (ej: /reload, /say test)',
        inputSchema: {
          type: 'object',
          properties: {
            command: {
              type: 'string',
              description: 'Comando a ejecutar (sin el slash inicial)',
            },
          },
          required: ['command'],
        },
      },
      {
        name: 'reload_resource_pack',
        description: 'Recarga el resource pack actual sin reinstalar',
        inputSchema: {
          type: 'object',
          properties: {},
        },
      },
      {
        name: 'evaluate_script',
        description: 'Ejecuta código JavaScript en el contexto de Minecraft',
        inputSchema: {
          type: 'object',
          properties: {
            code: {
              type: 'string',
              description: 'Código JavaScript a ejecutar',
            },
          },
          required: ['code'],
        },
      },
    ],
  };
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  switch (name) {
    case 'check_debug_port': {
      const listening = await checkPort();
      return {
        content: [
          {
            type: 'text',
            text: listening
              ? `✓ Puerto ${DEBUG_PORT} está escuchando en ${DEBUG_HOST}\n\nMinecraft está listo para recibir conexión de debugger.`
              : `✗ Puerto ${DEBUG_PORT} NO está escuchando\n\nPara activar:\n1. Abre un mundo en Minecraft Bedrock\n2. Ejecuta: /script debugger listen ${DEBUG_PORT}\n3. Verifica que el mundo tenga cheats habilitados`,
          },
        ],
      };
    }

    case 'connect_to_debugger': {
      const listening = await checkPort();
      if (!listening) {
        return {
          content: [
            {
              type: 'text',
              text: `✗ No se puede conectar: puerto ${DEBUG_PORT} no está escuchando\n\nEjecuta en Minecraft: /script debugger listen ${DEBUG_PORT}`,
            },
          ],
          isError: true,
        };
      }

      if (dapProcess) {
        return {
          content: [
            {
              type: 'text',
              text: 'Ya hay una conexión activa al debugger',
            },
          ],
        };
      }

      startDapAdapter();
      
      // Esperar un momento para que se conecte
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      if (dapConnected) {
        return {
          content: [
            {
              type: 'text',
              text: `✓ Conectado al debugger de Minecraft en ${DEBUG_HOST}:${DEBUG_PORT}\n\nAhora puedes usar evaluate_script para ejecutar código JavaScript.`,
            },
          ],
        };
      } else {
        return {
          content: [
            {
              type: 'text',
              text: 'Conectando... espera unos segundos y vuelve a intentar',
            },
          ],
        };
      }
    }

    case 'disconnect_from_debugger': {
      if (dapProcess) {
        dapProcess.kill();
        dapProcess = null;
        dapConnected = false;
        return {
          content: [
            {
              type: 'text',
              text: 'Desconectado del debugger',
            },
          ],
        };
      } else {
        return {
          content: [
            {
              type: 'text',
              text: 'No hay conexión activa',
            },
          ],
        };
      }
    }

    case 'evaluate_script': {
      if (!dapConnected) {
        return {
          content: [
            {
              type: 'text',
              text: 'No hay conexión al debugger. Ejecuta connect_to_debugger primero.',
            },
          ],
          isError: true,
        };
      }

      // Por ahora, esto requiere implementar el protocolo completo de evaluación
      // Es complejo porque necesitamos un threadId y frameId válidos
      return {
        content: [
          {
            type: 'text',
            text: 'Evaluación de scripts aún no implementada completamente. Requiere frame activo y thread ID.',
          },
        ],
      };
    }

    default:
      return {
        content: [
          {
            type: 'text',
            text: `Herramienta desconocida: ${name}`,
          },
        ],
        isError: true,
      };
  }
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error('MCP Server: Minecraft Debug Connect');
  console.error(`Configuración: ${DEBUG_HOST}:${DEBUG_PORT}`);
}

main().catch((error) => {
  console.error('Error fatal:', error);
  process.exit(1);
});
