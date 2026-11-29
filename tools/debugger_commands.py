#!/usr/bin/env python3
"""
Debugging en tiempo real usando el script debugger de Minecraft Bedrock.
Permite ejecutar comandos y verificar resultados sin reinstalar el addon.
"""
import socket
import json
import sys
import time

class MinecraftDebugger:
    def __init__(self, host='127.0.0.1', port=19145):
        self.host = host
        self.port = port
        self.socket = None
        
    def connect(self):
        """Conecta al debugger de Minecraft."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            print(f"✓ Conectado al debugger en {self.host}:{self.port}")
            return True
        except Exception as e:
            print(f"✗ No se pudo conectar: {e}")
            return False
    
    def disconnect(self):
        """Desconecta del debugger."""
        if self.socket:
            self.socket.close()
            self.socket = None
            print("✓ Desconectado del debugger")
    
    def send_command(self, command):
        """
        Envía un comando a Minecraft.
        Nota: El script debugger usa el protocolo DAP (Debug Adapter Protocol).
        Para ejecutar comandos de Minecraft, necesitamos usar el protocolo correcto.
        """
        if not self.socket:
            print("✗ No hay conexión activa")
            return None
        
        try:
            # El script debugger de Minecraft usa DAP
            # Para ejecutar comandos, necesitamos enviar un mensaje DAP
            message = {
                "type": "request",
                "command": "evaluate",
                "arguments": {
                    "expression": command,
                    "context": "repl"
                }
            }
            
            json_str = json.dumps(message)
            header = f"Content-Length: {len(json_str)}\r\n\r\n"
            
            self.socket.send(header.encode() + json_str.encode())
            
            # Leer respuesta
            response = self.socket.recv(4096)
            return response.decode()
            
        except Exception as e:
            print(f"✗ Error enviando comando: {e}")
            return None

def execute_minecraft_command(command):
    """
    Ejecuta un comando de Minecraft usando el debugger.
    Para esto necesitamos que el addon tenga un behavior pack con scripts.
    """
    debugger = MinecraftDebugger()
    
    if not debugger.connect():
        return False
    
    try:
        print(f"\nEjecutando: {command}")
        result = debugger.send_command(command)
        if result:
            print(f"Respuesta: {result[:200]}")
            return True
        return False
    finally:
        debugger.disconnect()

def check_entity_in_world(entity_type="cobblemon:charizard"):
    """Verifica si una entidad existe en el mundo."""
    debugger = MinecraftDebugger()
    
    if not debugger.connect():
        return None
    
    try:
        # Usar el comando /testfor para verificar entidades
        command = f"/testfor @e[type={entity_type}]"
        result = debugger.send_command(command)
        return result
    finally:
        debugger.disconnect()

def main():
    if len(sys.argv) < 2:
        print("Uso:")
        print("  py tools/debugger_commands.py execute <comando>")
        print("  py tools/debugger_commands.py check <tipo_entidad>")
        print("  py tools/debugger_commands.py spawn <tipo_entidad>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "execute":
        if len(sys.argv) < 3:
            print("Uso: py tools/debugger_commands.py execute <comando>")
            sys.exit(1)
        mc_command = " ".join(sys.argv[2:])
        execute_minecraft_command(mc_command)
    
    elif command == "check":
        if len(sys.argv) < 3:
            print("Uso: py tools/debugger_commands.py check <tipo_entidad>")
            sys.exit(1)
        entity_type = sys.argv[2]
        check_entity_in_world(entity_type)
    
    elif command == "spawn":
        if len(sys.argv) < 3:
            print("Uso: py tools/debugger_commands.py spawn <tipo_entidad>")
            sys.exit(1)
        entity_type = sys.argv[2]
        execute_minecraft_command(f"/summon {entity_type} ~ ~ ~")
    
    else:
        print(f"Comando desconocido: {command}")
        sys.exit(1)

if __name__ == "__main__":
    main()
