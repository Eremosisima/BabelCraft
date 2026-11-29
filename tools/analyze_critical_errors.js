#!/usr/bin/env node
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

// Contar errores por categoría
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
const errorLines = [];

for (const line of lines) {
  if (line.includes('error') || line.includes('Error')) {
    totalErrors++;
    errorLines.push(line);
    
    let categorized = false;
    for (const cat of Object.keys(categories)) {
      if (line.includes(`[${cat}]`)) {
        categories[cat]++;
        categorized = true;
        break;
      }
    }
    if (!categorized) categories.Other++;
  }
}

console.log('=== RESUMEN DE ERRORES ===');
console.log(`Total: ${totalErrors}`);
console.log('\nPor categoría:');
for (const [cat, count] of Object.entries(categories).sort((a, b) => b[1] - a[1])) {
  if (count > 0) {
    console.log(`  ${cat}: ${count}`);
  }
}

// Analizar errores específicos
console.log('\n=== ERRORES CRÍTICOS ===');

// Render controllers (causa de invisibilidad)
const renderErrors = errorLines.filter(l => l.includes('render controller') || l.includes('Render'));
console.log(`\nRender Controller errors: ${renderErrors.length}`);
if (renderErrors.length > 0) {
  console.log('Primeros 10:');
  renderErrors.slice(0, 10).forEach(l => console.log('  ' + l.substring(0, 150)));
}

// Material instances
const materialErrors = errorLines.filter(l => l.includes('MaterialInstances'));
console.log(`\nMaterialInstances errors: ${materialErrors.length}`);
if (materialErrors.length > 0) {
  console.log('Primeros 5:');
  materialErrors.slice(0, 5).forEach(l => console.log('  ' + l.substring(0, 150)));
}

// Molang
const molangErrors = errorLines.filter(l => l.includes('[Molang]'));
console.log(`\nMolang errors: ${molangErrors.length}`);
if (molangErrors.length > 0) {
  console.log('Primeros 5:');
  molangErrors.slice(0, 5).forEach(l => console.log('  ' + l.substring(0, 150)));
}

// Geometry
const geometryErrors = errorLines.filter(l => l.includes('[Geometry]'));
console.log(`\nGeometry errors: ${geometryErrors.length}`);
if (geometryErrors.length > 0) {
  console.log('Primeros 5:');
  geometryErrors.slice(0, 5).forEach(l => console.log('  ' + l.substring(0, 150)));
}
