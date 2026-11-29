#!/usr/bin/env node
/**
 * Analiza errores específicos de Molang y MaterialInstances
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

// Analizar errores de Molang
console.log('=== ERRORES DE MOLANG ===\n');
const molangErrors = lines.filter(l => l.includes('[Molang]') && (l.includes('error') || l.includes('Error')));

console.log(`Total: ${molangErrors.length}\n`);

// Agrupar por tipo de error
const molangTypes = {};
for (const line of molangErrors) {
  const match = line.match(/\[Molang\]\[error\]-(.+)/);
  if (match) {
    const msg = match[1];
    
    let type = 'other';
    if (msg.includes('math.abs')) type = 'math.abs';
    else if (msg.includes('q.r.')) type = 'q.r._queries';
    else if (msg.includes('variable.')) type = 'variable_undefined';
    else if (msg.includes('query.')) type = 'query_unsupported';
    else if (msg.includes('animation.')) type = 'animation_ref';
    else if (msg.includes('Unknown query')) type = 'unknown_query';
    
    if (!molangTypes[type]) molangTypes[type] = { count: 0, examples: [] };
    molangTypes[type].count++;
    if (molangTypes[type].examples.length < 5) {
      molangTypes[type].examples.push(line.substring(0, 200));
    }
  }
}

console.log('Errores de Molang por tipo:');
for (const [type, data] of Object.entries(molangTypes).sort((a, b) => b[1].count - a[1].count)) {
  console.log(`\n${type}: ${data.count} errores`);
  console.log('Ejemplos:');
  data.examples.forEach(ex => console.log(`  ${ex}`));
}

// Analizar errores de MaterialInstances
console.log('\n\n=== ERRORES DE MATERIALINSTANCES ===\n');
const materialErrors = lines.filter(l => l.includes('MaterialInstances') && (l.includes('error') || l.includes('Error')));

console.log(`Total: ${materialErrors.length}\n`);

// Agrupar por bloque
const materialBlocks = {};
for (const line of materialErrors) {
  const match = line.match(/components -> minecraft:material_instances -> ([^\s:]+)/);
  if (match) {
    const block = match[1];
    if (!materialBlocks[block]) materialBlocks[block] = { count: 0, examples: [] };
    materialBlocks[block].count++;
    if (materialBlocks[block].examples.length < 3) {
      materialBlocks[block].examples.push(line);
    }
  }
}

console.log('Bloques con errores de MaterialInstances:');
for (const [block, data] of Object.entries(materialBlocks).sort((a, b) => b[1].count - a[1].count)) {
  console.log(`\n${block}: ${data.count} errores`);
  data.examples.forEach(ex => console.log(`  ${ex.substring(0, 150)}`));
}

// Analizar errores de Animation
console.log('\n\n=== ERRORES DE ANIMATION ===\n');
const animationErrors = lines.filter(l => l.includes('[Animation]') && (l.includes('error') || l.includes('Error')));

console.log(`Total: ${animationErrors.length}\n`);

const animTypes = {};
for (const line of animationErrors) {
  const match = line.match(/\[Animation\]\[error\]-(.+)/);
  if (match) {
    const msg = match[1];
    
    let type = 'other';
    if (msg.includes('animation_length')) type = 'animation_length';
    else if (msg.includes('keyframe')) type = 'keyframe_error';
    else if (msg.includes('bone')) type = 'bone_error';
    else if (msg.includes('loop')) type = 'loop_error';
    
    if (!animTypes[type]) animTypes[type] = { count: 0, examples: [] };
    animTypes[type].count++;
    if (animTypes[type].examples.length < 5) {
      animTypes[type].examples.push(line.substring(0, 200));
    }
  }
}

console.log('Errores de Animation por tipo:');
for (const [type, data] of Object.entries(animTypes).sort((a, b) => b[1].count - a[1].count)) {
  console.log(`\n${type}: ${data.count} errores`);
  console.log('Ejemplos:');
  data.examples.forEach(ex => console.log(`  ${ex}`));
}
