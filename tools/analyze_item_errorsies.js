#!/usr/bin/env node
/**
 * Analiza errores específicos de items
 */
const fs = require('fs');
const path = require('path');

const logsDir = process.env.APPDATA + '\\Minecraft Bedrock\\logs';
const files = fs.readdirSync(logsDir)
  .filter(f => f.startsWith('ContentLog') && f.endsWith('.txt'))
  .sort()
  .reverse();

if (files.length === 0) {
  console.log('No se encontró ningún content log');
  process.exit(1);
}

const logPath = path.join(logsDir, files[0]);
const content = fs.readFileSync(logPath, 'utf-8');
const lines = content.split('\n');

console.log(`Analizando: ${files[0]}\n`);

// Filtrar solo errores de Item
const itemErrors = lines.filter(l => l.includes('[Item]') && (l.includes('error') || l.includes('Error')));

console.log(`Total de errores de Item: ${itemErrors.length}\n`);

// Agrupar por tipo de error
const errorTypes = {};

for (const line of itemErrors) {
  // Extraer el mensaje después de [Item][error]-
  const match = line.match(/\[Item\]\[error\]-(.+)/);
  if (match) {
    const msg = match[1].substring(0, 100); // Primeros 100 caracteres
    
    // Clasificar por patrón
    let type = 'other';
    if (msg.includes('Error Parsing Item')) type = 'parse_error';
    else if (msg.includes('texture')) type = 'texture';
    else if (msg.includes('geometry')) type = 'geometry';
    else if (msg.includes('render')) type = 'render';
    else if (msg.includes('model')) type = 'model';
    
    if (!errorTypes[type]) errorTypes[type] = { count: 0, examples: [] };
    errorTypes[type].count++;
    if (errorTypes[type].examples.length < 3) {
      errorTypes[type].examples.push(line);
    }
  }
}

console.log('=== ERRORES DE ITEM POR TIPO ===\n');
for (const [type, data] of Object.entries(errorTypes).sort((a, b) => b[1].count - a[1].count)) {
  console.log(`${type}: ${data.count} errores`);
  console.log('Ejemplos:');
  data.examples.forEach(ex => console.log(`  ${ex.substring(0, 150)}`));
  console.log('');
}

// Buscar patrones específicos de texturas
console.log('=== ANÁLISIS DE TEXTURAS ===\n');
const textureErrors = lines.filter(l => 
  (l.includes('texture') || l.includes('Texture')) && 
  (l.includes('error') || l.includes('Error')) &&
  !l.includes('[Item]')
);

console.log(`Errores de textura fuera de Item: ${textureErrors.length}`);
if (textureErrors.length > 0) {
  console.log('Primeros 10:');
  textureErrors.slice(0, 10).forEach(l => console.log(`  ${l.substring(0, 150)}`));
}

// Buscar errores de spawn/structures
console.log('\n=== ERRORES DE SPAWN/STRUCTURES ===\n');
const spawnErrors = lines.filter(l => 
  (l.includes('spawn') || l.includes('structure') || l.includes('Spawn') || l.includes('Structure')) && 
  (l.includes('error') || l.includes('Error'))
);

console.log(`Errores de spawn/structures: ${spawnErrors.length}`);
if (spawnErrors.length > 0) {
  console.log('Primeros 10:');
  spawnErrors.slice(0, 10).forEach(l => console.log(`  ${l.substring(0, 150)}`));
}
