#!/usr/bin/env python3
"""
Análisis de Content Logs de Minecraft Bedrock
Herramienta para identificar y categorizar errores en addons
"""

import os
import re
from pathlib import Path
from collections import defaultdict, Counter

# Ubicación de logs de Minecraft Bedrock en Windows
BEDROCK_LOGS_DIR = Path(os.environ.get('APPDATA', '')) / 'Minecraft Bedrock' / 'logs'

def get_latest_log(second_latest=False):
    """Obtiene el content log más reciente (o el segundo más reciente)"""
    if not BEDROCK_LOGS_DIR.exists():
        return None
    
    logs = sorted(BEDROCK_LOGS_DIR.glob('ContentLog*.txt'))
    if not logs:
        return None
    
    if second_latest and len(logs) > 1:
        return logs[-2]
    return logs[-1]

def parse_log_line(line):
    """Parsea una línea de log"""
    # Formato: timestamp[category][level]-message
    pattern = r'^(\d+:\d+:\d+)\[(\w+)\]\[(\w+)\]-(.+)$'
    match = re.match(pattern, line.strip())
    if not match:
        return None
    
    return {
        'timestamp': match.group(1),
        'category': match.group(2),
        'level': match.group(3),
        'message': match.group(4).strip()
    }

def analyze_logs(log_path=None, second_latest=False):
    """Analiza el content log completo"""
    if log_path is None:
        log_path = get_latest_log(second_latest=second_latest)
    
    if not log_path or not log_path.exists():
        print(f"No se encontró el log en: {log_path}")
        return
    
    print(f"Analizando: {log_path.name}")
    print("=" * 80)
    
    errors = []
    warnings = []
    error_patterns = Counter()
    category_counts = defaultdict(int)
    
    with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line_num, line in enumerate(f, 1):
            parsed = parse_log_line(line)
            if not parsed:
                continue
            
            if parsed['level'] == 'error':
                errors.append({
                    'line': line_num,
                    **parsed
                })
                error_patterns[parsed['message']] += 1
                category_counts[parsed['category']] += 1
            elif parsed['level'] == 'warning':
                warnings.append({
                    'line': line_num,
                    **parsed
                })
    
    # Resumen
    print(f"\n[RESUMEN]")
    print(f"Total de errores: {len(errors)}")
    print(f"Total de warnings: {len(warnings)}")
    
    # Errores por categoría
    print(f"\n[ERRORES POR CATEGORIA]")
    for category, count in sorted(category_counts.items(), key=lambda x: -x[1]):
        print(f"  {category:20s}: {count}")
    
    # Patrones de errores más comunes
    print(f"\n[PATRONES DE ERRORES (Top 20)]")
    for pattern, count in error_patterns.most_common(20):
        print(f"  [{count:3d}] {pattern[:70]}")
    
    # Errores únicos
    print(f"\n[ERRORES UNICOS]")
    for pattern, count in error_patterns.items():
        if count == 1:
            print(f"  {pattern[:80]}")
    
    # Mostrar primeros errores de cada tipo
    print(f"\n[EJEMPLOS DE ERRORES]")
    shown = set()
    for error in errors[:100]:
        if error['message'] not in shown and len(shown) < 10:
            shown.add(error['message'])
            print(f"  [Linea {error['line']}] [{error['category']}] {error['message'][:80]}")
    
    return {
        'errors': errors,
        'warnings': warnings,
        'error_patterns': error_patterns,
        'category_counts': category_counts
    }

def search_errors(pattern, category=None, log_path=None, second_latest=False):
    """Busca errores específicos en el log"""
    if log_path is None:
        log_path = get_latest_log(second_latest=second_latest)
    
    if not log_path or not log_path.exists():
        print(f"No se encontró el log en: {log_path}")
        return []
    
    results = []
    regex = re.compile(pattern, re.IGNORECASE)
    
    with open(log_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line_num, line in enumerate(f, 1):
            parsed = parse_log_line(line)
            if not parsed or parsed['level'] != 'error':
                continue
            
            if regex.search(parsed['message']):
                if category and parsed['category'].lower() != category.lower():
                    continue
                
                results.append({
                    'line': line_num,
                    **parsed
                })
    
    print(f"Busqueda de '{pattern}' en {log_path.name}")
    print(f"Coincidencias: {len(results)}")
    print("=" * 80)
    
    for result in results[:50]:
        print(f"  [Linea {result['line']}] [{result['category']}] {result['message'][:80]}")
    
    return results

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        # Modo búsqueda
        pattern = sys.argv[1]
        category = sys.argv[2] if len(sys.argv) > 2 else None
        search_errors(pattern, category)
    else:
        # Modo análisis completo
        analyze_logs()
