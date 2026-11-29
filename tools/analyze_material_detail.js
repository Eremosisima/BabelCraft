#!/usr/bin/env node
/**
 * Analiza en detalle los errores de MaterialInstances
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

// Analizar errores de MaterialInstances en detalle
console.log('=== ANÁLISIS DETALLADO DE MATERIALINSTANCES ===\n');
const materialErrors = lines.filter(l => l.includes('MaterialInstances') && (l.includes('error') || l.includes('Error')));

console.log(`Total: ${materialErrors.length}\n`);

// Mostrar todas las líneas completas para ver el patrón
console.log('Todas las líneas de error (primeras 32):');
materialErrors.slice(0, 32).forEach((line, i) => {
  console.log(`\n[${i + 1}] ${line}`);
});

// Buscar patrones en las líneas
console.log('\n\n=== PATRONES DETECTADOS ===\n');

const patterns = {};
for (const line of materialErrors) {
  // Buscar el nombre del bloque/item
  const blockMatch = line.match(/minecraft:material_instances\s*->\s*([^\s]+)/);
  if (blockMatch) {
    const block = blockMatch[1];
    patterns[block] = (patterns[block] || 0) + 1;
  }
}

console.log('Bloques/items con errores:');
for (const [block, count] of Object.entries(patterns).sort((a, b) => b[1] - a[1])) {
  console.log(`  ${block}: ${count} veces`);
}

// Analizar errores de Molang en detalle
console.log('\n\n=== ANÁLISIS DETALLADO DE MOLANG ===\n');
const molangErrors = lines.filter(l => l.includes('[Molang]') && (l.includes('error') || l.includes('Error')));

console.log(`Total: ${molangErrors.length}\n`);

// Buscar patrones específicos
const molangPatterns = {
  'animation_not_found': 0,
  'query_not_found': 0,
  'variable_not_found': 0,
  'syntax_error': 0,
  'other': 0
};

for (const line of molangErrors) {
  if (line.includes('animation') && line.includes('not found')) {
    molangPatterns.animation_not_found++;
  } else if (line.includes('query') && (line.includes('not found') || line.includes('unknown'))) {
    molangPatterns.query_not_found++;
  } else if (line.includes('variable') && line.includes('not found')) {
    molangPatterns.variable_not_found++;
  } else if (line.includes('syntax') || line.includes('parse')) {
    molangPatterns.syntax_error++;
  } else {
    molangPatterns.other++;
  }
}

console.log('Patrones de errores de Molang:');
for (const [pattern, count] of Object.entries(molangPatterns)) {
  console.log(`  ${pattern}: ${count}`);
}

// Mostrar ejemplos de cada tipo
console.log('\nEjemplos de animation_not_found:');
molangErrors.filter(l => l.includes('animation') && l.includes('not found'))
  .slice(0, 5)
  .forEach(l => console.log(`  ${l.substring(0, 200)}`));

console.log('\nEjemplos de query_not_found:');
molangErrors.filter(l => (l.includes('query') && (l.includes('not found') || l.includes('unknown'))))
  .slice(0, 5)
  .forEach(l => console.log(`  ${l.substring(0, 200)}`));
