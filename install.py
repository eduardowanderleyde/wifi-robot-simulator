#!/usr/bin/env python3
"""
Script de instalação automática do Wi-Fi Robot Simulator
Instala dependências e configura o ambiente
"""

import subprocess
import sys
import os
from pathlib import Path

def check_python_version():
    """Verifica se a versão do Python é compatível"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ é necessário")
        print(f"   Versão atual: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detectado")
    return True

def install_requirements():
    """Instala as dependências do requirements.txt"""
    print("📦 Instalando dependências...")
    
    try:
        # Verificar se requirements.txt existe
        if not Path("requirements.txt").exists():
            print("❌ Arquivo requirements.txt não encontrado")
            return False
        
        # Instalar dependências
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Dependências instaladas com sucesso!")
            return True
        else:
            print(f"❌ Erro ao instalar dependências:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Erro durante instalação: {e}")
        return False

def create_directories():
    """Cria diretórios necessários"""
    print("📁 Criando diretórios...")
    
    directories = ["logs", "backups", "exports"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ {directory}/")
    
    return True

def check_files():
    """Verifica se todos os arquivos necessários existem"""
    print("🔍 Verificando arquivos...")
    
    required_files = [
        "main.py",
        "index.html", 
        "config.py",
        "requirements.txt"
    ]
    
    missing_files = []
    
    for file in required_files:
        if Path(file).exists():
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file}")
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Arquivos faltando: {', '.join(missing_files)}")
        return False
    
    return True

def test_imports():
    """Testa se as dependências podem ser importadas"""
    print("🧪 Testando imports...")
    
    try:
        import fastapi
        print("   ✅ fastapi")
        
        import uvicorn
        print("   ✅ uvicorn")
        
        import pydantic
        print("   ✅ pydantic")
        
        import sqlalchemy
        print("   ✅ sqlalchemy")
        
        return True
        
    except ImportError as e:
        print(f"❌ Erro de import: {e}")
        return False

def create_startup_scripts():
    """Cria scripts de inicialização para diferentes sistemas"""
    print("📝 Criando scripts de inicialização...")
    
    # Script para Windows
    if os.name == 'nt':
        with open("start.bat", "w") as f:
            f.write("@echo off\n")
            f.write("echo Iniciando Wi-Fi Robot Simulator...\n")
            f.write("python main.py\n")
            f.write("pause\n")
        print("   ✅ start.bat (Windows)")
    
    # Script para Unix/Linux/Mac
    with open("start.sh", "w") as f:
        f.write("#!/bin/bash\n")
        f.write("echo 'Iniciando Wi-Fi Robot Simulator...'\n")
        f.write("python3 main.py\n")
    
    # Tornar executável no Unix
    if os.name != 'nt':
        os.chmod("start.sh", 0o755)
        print("   ✅ start.sh (Unix/Linux/Mac)")
    
    return True

def show_next_steps():
    """Mostra os próximos passos para o usuário"""
    print("\n" + "="*50)
    print("🎉 Instalação concluída com sucesso!")
    print("="*50)
    print()
    print("📱 Para usar o sistema:")
    print()
    
    if os.name == 'nt':
        print("   Windows:")
        print("   1. Execute: start.bat")
        print("   2. Ou execute: python main.py")
    else:
        print("   Unix/Linux/Mac:")
        print("   1. Execute: ./start.sh")
        print("   2. Ou execute: python3 main.py")
        print("   3. Ou execute: python start.py")
    
    print()
    print("   3. Abra o navegador em: http://localhost:8000")
    print("   4. Clique em 'Criar Cenário Demo' para começar")
    print()
    print("🧪 Para testar a API:")
    print("   python test_system.py")
    print()
    print("📚 Documentação completa: README.md")
    print("🔧 Configurações: config.py")

def main():
    """Função principal de instalação"""
    print("🚀 Instalador do Wi-Fi Robot Simulator")
    print("="*50)
    print()
    
    # Verificar Python
    if not check_python_version():
        return
    
    print()
    
    # Verificar arquivos
    if not check_files():
        return
    
    print()
    
    # Instalar dependências
    if not install_requirements():
        return
    
    print()
    
    # Testar imports
    if not test_imports():
        return
    
    print()
    
    # Criar diretórios
    if not create_directories():
        return
    
    print()
    
    # Criar scripts de inicialização
    if not create_startup_scripts():
        return
    
    print()
    
    # Mostrar próximos passos
    show_next_steps()

if __name__ == "__main__":
    main()
