#!/usr/bin/env python3
"""
Herramienta de debugging en tiempo real para Minecraft Bedrock.
Permite recargar el resource pack y analizar logs sin reinstalar el addon.
"""
import sys
import os
import time
import json
from pathlib import Path

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.analyze_bedrock_logs import analyze_logs, search_errors

def reload_resource_pack():
    """Recarga el resource pack usando el comando /reload de Minecraft."""
    print("=" * 80)
    print("RELOADING RESOURCE PACK")
    print("=" * 80)
    print("\nPor favor, ejecuta el siguiente comando en Minecraft:")
    print("  /reload")
    print("\nO si tienes el debugger activo, puedes usar:")
    print("  /script debugger reload")
    print("\nEsperando 3 segundos para que Minecraft procese el reload...")
    time.sleep(3)
    print("Reload completado.\n")

def quick_analyze():
    """Análisis rápido de errores críticos."""
    print("=" * 80)
    print("ANÁLISIS RÁPIDO DE ERRORES")
    print("=" * 80)
    
    # Analizar errores de render controller (invisibilidad)
    print("\n1. Errores de Render Controller (causa de invisibilidad):")
    render_errors = search_errors("render controller")
    
    # Analizar errores de material instances
    print("\n2. Errores de Material Instances:")
    material_errors = search_errors("MaterialInstances")
    
    # Analizar errores de Molang
    print("\n3. Errores de Molang (expresiones inválidas):")
    molang_errors = search_errors("Molang")
    
    # Resumen general
    print("\n4. Resumen general:")
    analyze_logs()

def check_entity_visibility(entity_name="charizard"):
    """Verifica si una entidad específica tiene errores de renderizado."""
    print(f"\n{'=' * 80}")
    print(f"VERIFICANDO ENTIDAD: {entity_name}")
    print("=" * 80)
    
    # Buscar errores específicos de la entidad
    entity_errors = search_errors(entity_name)
    
    if len(entity_errors) == 0:
        print(f"\n✓ No se encontraron errores para {entity_name}")
    else:
        print(f"\n✗ Se encontraron {len(entity_errors)} errores para {entity_name}")

def main():
    """Flujo de trabajo iterativo de debugging."""
    if len(sys.argv) < 2:
        print("Uso:")
        print("  py tools/minecraft_live_debug.py reload      - Recargar resource pack")
        print("  py tools/minecraft_live_debug.py analyze     - Analizar errores")
        print("  py tools/minecraft_live_debug.py check <name> - Verificar entidad específica")
        print("  py tools/minecraft_live_debug.py full        - Reload + análisis completo")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "reload":
        reload_resource_pack()
    
    elif command == "analyze":
        quick_analyze()
    
    elif command == "check":
        if len(sys.argv) < 3:
            print("Uso: py tools/minecraft_live_debug.py check <nombre_entidad>")
            sys.exit(1)
        entity_name = sys.argv[2]
        check_entity_visibility(entity_name)
    
    elif command == "full":
        reload_resource_pack()
        quick_analyze()
    
    else:
        print(f"Comando desconocido: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
