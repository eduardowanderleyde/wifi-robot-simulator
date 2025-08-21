#!/usr/bin/env python3
"""
Script de inicialização do Wi-Fi Robot Simulator
Inicia o servidor e abre o navegador automaticamente
"""

import subprocess
import sys
import time
import webbrowser
import os
from pathlib import Path

def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    try:
        import fastapi
        import uvicorn
        import pydantic
        import sqlalchemy
        print("✅ Todas as dependências estão instaladas")
        return True
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        print("💡 Execute: pip install -r requirements.txt")
        return False

def start_server():
    """Inicia o servidor FastAPI"""
    print("🚀 Iniciando servidor Wi-Fi Robot Simulator...")
    
    try:
        # Verificar se main.py existe
        if not Path("main.py").exists():
            print("❌ Arquivo main.py não encontrado!")
            return False
        
        # Iniciar servidor em background
        process = subprocess.Popen([
            sys.executable, "main.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Aguardar servidor inicializar
        print("⏳ Aguardando servidor inicializar...")
        time.sleep(3)
        
        # Verificar se servidor está rodando
        try:
            import requests
            response = requests.get("http://localhost:8000", timeout=5)
            if response.status_code == 200:
                print("✅ Servidor iniciado com sucesso!")
                return True, process
            else:
                print(f"❌ Servidor retornou status {response.status_code}")
                return False, process
        except Exception as e:
            print(f"❌ Erro ao conectar com servidor: {e}")
            return False, process
            
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        return False, None

def open_browser():
    """Abre o navegador na aplicação"""
    print("🌐 Abrindo navegador...")
    try:
        webbrowser.open("http://localhost:8000")
        print("✅ Navegador aberto!")
    except Exception as e:
        print(f"❌ Erro ao abrir navegador: {e}")
        print("💡 Abra manualmente: http://localhost:8000")

def main():
    """Função principal"""
    print("=" * 50)
    print("🌐 Wi-Fi Robot Simulator")
    print("=" * 50)
    print()
    
    # Verificar dependências
    if not check_dependencies():
        return
    
    print()
    
    # Iniciar servidor
    success, process = start_server()
    if not success:
        print("❌ Falha ao iniciar servidor")
        if process:
            process.terminate()
        return
    
    print()
    
    # Abrir navegador
    open_browser()
    
    print()
    print("🎉 Sistema iniciado com sucesso!")
    print("📍 URL: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print()
    print("💡 Para parar o servidor, pressione Ctrl+C")
    print()
    
    try:
        # Manter script rodando
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Parando servidor...")
        if process:
            process.terminate()
        print("✅ Servidor parado!")

if __name__ == "__main__":
    main()
