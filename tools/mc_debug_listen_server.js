#!/usr/bin/env node
/**
 * Minimal DAP driver to host a Minecraft Bedrock script debugger "listen" server.
 * This lets Minecraft connect via: /script debugger connect <host> <port>
 *
 * Requires a built debug adapter (e.g. Paperweightt/minecraft-debugger -> dist/adapter.js).
 *
 * Usage:
 *   node tools/mc_debug_listen_server.js --adapter tools/minecraft-debugger-standalone/dist/adapter.js --port 19144 --localRoot .
 *   node tools/mc_debug_listen_server.js --adapter tools/minecraft-debugger-standalone/dist/adapter.js --port 19144 --passcode babelcraft
 */

const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

function parseArgs(argv) {
  const args = { port: 19144, host: '127.0.0.1', localRoot: process.cwd(), passcode: null, adapter: null };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    const next = argv[i + 1];
    if (a === '--port' && next) { args.port = parseInt(next, 10); i++; }
    else if (a === '--host' && next) { args.host = next; i++; }
    else if (a === '--localRoot' && next) { args.localRoot = path.resolve(next); i++; }
    else if (a === '--passcode' && next) { args.passcode = next; i++; }
    else if (a === '--adapter' && next) { args.adapter = path.resolve(next); i++; }
    else if (a === '--help' || a === '-h') args.help = true;
  }
  return args;
}

const args = parseArgs(process.argv);
if (args.help) {
  console.log('Usage: node tools/mc_debug_listen_server.js --adapter <path-to-adapter.js> [--port 19144] [--host 127.0.0.1] [--localRoot <dir>] [--passcode <code>]');
  process.exit(0);
}

function findAdapter() {
  const candidates = [
    args.adapter,
    path.join(__dirname, 'minecraft-debugger-standalone', 'dist', 'adapter.js'),
    path.join(__dirname, 'minecraft-debugger-standalone', 'out', 'adapter.js'),
    path.join(__dirname, 'minecraft-debugger', 'dist', 'adapter.js'),
  ].filter(Boolean);
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  return null;
}

const adapterPath = findAdapter();
if (!adapterPath) {
  console.error('Debug adapter not found. Build a compatible minecraft-js debug adapter first.');
  console.error('Tried: --adapter, tools/minecraft-debugger-standalone/dist/adapter.js, tools/minecraft-debugger/dist/adapter.js');
  console.error('Example: cd tools/minecraft-debugger-standalone && npm install && npm run compile');
  process.exit(1);
}

console.log(`[mc-debug-listen] Adapter: ${adapterPath}`);
console.log(`[mc-debug-listen] Listen config: mode=listen port=${args.port} localRoot=${args.localRoot}${args.passcode ? ' passcode=<set>' : ''}`);
console.log(`[mc-debug-listen] From Minecraft run: /script debugger connect ${args.host === '0.0.0.0' ? '<this-host-ip>' : args.host} ${args.port}`);

const child = spawn(process.execPath, [adapterPath], {
  stdio: ['pipe', 'pipe', 'pipe'],
  cwd: path.dirname(adapterPath),
  env: process.env,
});

let seq = 1;
let outBuf = Buffer.alloc(0);
const pending = new Map();

function sendMessage(msg) {
  const json = JSON.stringify(msg);
  const payload = `Content-Length: ${Buffer.byteLength(json, 'utf8')}\r\n\r\n${json}`;
  child.stdin.write(payload, 'utf8');
}

function sendRequest(command, argumentsObj) {
  const req = { seq: seq++, type: 'request', command, arguments: argumentsObj || {} };
  return new Promise((resolve, reject) => {
    pending.set(req.seq, { command, resolve, reject });
    sendMessage(req);
  });
}

function handleMessage(msg) {
  if (msg.type === 'response') {
    const p = pending.get(msg.request_seq);
    if (p) {
      pending.delete(msg.request_seq);
      if (msg.success) p.resolve(msg);
      else p.reject(new Error(`${p.command} failed: ${msg.message || 'unknown error'}`));
    } else {
      console.log('[dap response]', JSON.stringify(msg));
    }
    return;
  }
  if (msg.type === 'event') {
    if (msg.event === 'output') {
      const out = msg.body && msg.body.output ? msg.body.output : '';
      process.stdout.write(`[mc output] ${out}`);
      if (out && !out.endsWith('\n')) process.stdout.write('\n');
    } else if (msg.event === 'initialized') {
      console.log('[dap] initialized');
    } else if (msg.event === 'terminated') {
      console.log('[dap] terminated');
    } else if (msg.event === 'stopped' || msg.event === 'continued' || msg.event === 'thread' || msg.event === 'breakpoint') {
      console.log(`[dap event] ${msg.event} ${JSON.stringify(msg.body || {})}`);
    } else {
      console.log(`[dap event] ${msg.event}`);
    }
    return;
  }
  console.log('[dap]', JSON.stringify(msg));
}

child.stdout.on('data', (chunk) => {
  outBuf = Buffer.concat([outBuf, chunk]);
  while (true) {
    const headerEnd = outBuf.indexOf('\r\n\r\n');
    if (headerEnd === -1) break;
    const header = outBuf.slice(0, headerEnd).toString('utf8');
    const m = header.match(/Content-Length:\s*(\d+)/i);
    if (!m) {
      // try to recover by dropping header
      outBuf = outBuf.slice(headerEnd + 4);
      continue;
    }
    const len = parseInt(m[1], 10);
    const total = headerEnd + 4 + len;
    if (outBuf.length < total) break;
    const body = outBuf.slice(headerEnd + 4, total).toString('utf8');
    outBuf = outBuf.slice(total);
    try {
      handleMessage(JSON.parse(body));
    } catch (e) {
      console.error('[dap parse error]', e.message, body);
    }
  }
});

child.stderr.on('data', (d) => process.stderr.write(`[adapter stderr] ${d}`));
child.on('exit', (code, signal) => {
  console.log(`[adapter exit] code=${code} signal=${signal}`);
  process.exit(code || 0);
});

(async () => {
  try {
    await sendRequest('initialize', {
      clientID: 'mc-debug-listen-server',
      clientName: 'mc-debug-listen-server',
      adapterID: 'minecraft-js',
      pathFormat: 'path',
      linesStartAt1: true,
      columnsStartAt1: true,
      supportsVariableType: true,
      supportsVariablePaging: false,
      supportsRunInTerminalRequest: false,
    });
    console.log('[dap] initialize ok');

    const attachArgs = {
      type: 'minecraft-js',
      request: 'attach',
      name: 'Listen for Minecraft',
      mode: 'listen',
      host: args.host,
      port: args.port,
      localRoot: args.localRoot,
    };
    if (args.passcode) attachArgs.passcode = args.passcode;

    // Some adapters use 'attach', others may accept 'launch'; try attach first.
    try {
      await sendRequest('attach', attachArgs);
      console.log('[dap] attach(listen) ok');
    } catch (e) {
      console.log(`[dap] attach failed (${e.message}), trying launch...`);
      await sendRequest('launch', attachArgs);
      console.log('[dap] launch(listen) ok');
    }

    try {
      await sendRequest('configurationDone', {});
      console.log('[dap] configurationDone ok');
    } catch (e) {
      console.log(`[dap] configurationDone skipped/failed: ${e.message}`);
    }

    console.log('[mc-debug-listen] Ready. Waiting for Minecraft to connect...');
    console.log(`[mc-debug-listen] Run in Minecraft: /script debugger connect ${args.host === '0.0.0.0' ? '<this-host-ip>' : args.host} ${args.port}`);
  } catch (e) {
    console.error('[mc-debug-listen] Failed to start listen server:', e.message);
    console.error('Note: a compatible built minecraft-js debug adapter (dist/adapter.js) is required.');
    child.kill();
    process.exit(1);
  }
})();

process.on('SIGINT', () => { try { child.kill(); } catch {} process.exit(0); });
process.on('SIGTERM', () => { try { child.kill(); } catch {} process.exit(0); });
