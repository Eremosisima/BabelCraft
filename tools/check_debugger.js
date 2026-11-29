#!/usr/bin/env node
const net = require('net');

const PORT = process.argv[2] || 19145;
const HOST = '127.0.0.1';

const client = new net.Socket();

client.connect(PORT, HOST, () => {
    console.log(`✓ Debugger activo en ${HOST}:${PORT}`);
    client.destroy();
    process.exit(0);
});

client.on('error', (err) => {
    console.log(`✗ No se puede conectar al debugger en ${HOST}:${PORT}`);
    console.log(`  Error: ${err.message}`);
    console.log('\nVerifica que:');
    console.log('  1. Minecraft esté ejecutándose');
    console.log('  2. El debugger esté habilitado en Settings > Creator > Enable Debug');
    console.log('  3. El mundo tenga los experimentos necesarios activados');
    client.destroy();
    process.exit(1);
});
