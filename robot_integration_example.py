#!/usr/bin/env python3
"""
Exemplo de integração do Wi-Fi Robot Simulator com robôs reais
Demonstra como coletar dados Wi-Fi e enviar para o sistema
"""

import requests
import json
import time
import subprocess
import platform
from datetime import datetime
from typing import Dict, List, Optional

class WiFiRobotCollector:
    """Coletor de dados Wi-Fi para robôs"""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        self.scenario_id = None
        self.run_id = None
        
    def create_scenario(self, name: str, width: float, height: float, 
                       walls: List[Dict], aps: List[Dict], route: List[List[float]]) -> bool:
        """Cria um cenário no sistema"""
        try:
            scenario_data = {
                "name": name,
                "width": width,
                "height": height,
                "walls": walls,
                "aps": aps,
                "route": route
            }
            
            response = requests.post(f"{self.api_url}/scenario", json=scenario_data)
            if response.status_code == 200:
                result = response.json()
                self.scenario_id = result["scenario_id"]
                print(f"✅ Cenário criado: {self.scenario_id}")
                return True
            else:
                print(f"❌ Erro ao criar cenário: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Erro na criação do cenário: {e}")
            return False
    
    def start_run(self, source: str = "robot") -> bool:
        """Inicia um novo run de coleta"""
        if not self.scenario_id:
            print("❌ Nenhum cenário selecionado")
            return False
        
        try:
            # Por simplicidade, vamos simular um run
            # Em produção, você criaria um run real
            self.run_id = f"robot_run_{int(time.time())}"
            print(f"✅ Run iniciado: {self.run_id}")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao iniciar run: {e}")
            return False
    
    def collect_wifi_data(self, x: float, y: float) -> Optional[Dict]:
        """Coleta dados Wi-Fi em uma posição específica"""
        try:
            # Em um robô real, você executaria comandos como:
            # - iw dev wlan0 scan (para vizinhança)
            # - iw dev wlan0 link (para conexão atual)
            # - ping -c 3 gateway (para latência)
            # - iperf3 -t 5 (para throughput)
            
            # Por simplicidade, vamos simular dados
            wifi_data = {
                "timestamp": datetime.now().isoformat(),
                "x": x,
                "y": y,
                "bssid": "aa:bb:cc:dd:ee:ff",
                "ssid": "WiFi_Network",
                "rssi_dbm": -65 + (x + y) * 0.5,  # Simulação baseada na posição
                "channel": 6,
                "band": "2.4",
                "link_rate_mbps": 144,
                "latency_ms": 15 + (x + y) * 0.3,
                "packet_loss_pct": 0.1 + (x + y) * 0.05
            }
            
            return wifi_data
            
        except Exception as e:
            print(f"❌ Erro na coleta de dados Wi-Fi: {e}")
            return None
    
    def send_sample(self, wifi_data: Dict) -> bool:
        """Envia uma amostra para o sistema"""
        if not self.run_id:
            print("❌ Nenhum run ativo")
            return False
        
        try:
            # Em produção, você enviaria para o endpoint /ingest/{run_id}
            # Por simplicidade, vamos apenas logar
            print(f"📡 Amostra enviada: {wifi_data['x']:.1f}, {wifi_data['y']:.1f} - RSSI: {wifi_data['rssi_dbm']:.1f} dBm")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao enviar amostra: {e}")
            return False
    
    def collect_route_data(self, route: List[List[float]], interval: float = 2.0) -> bool:
        """Coleta dados ao longo de uma rota"""
        if not self.start_run():
            return False
        
        print(f"🚀 Iniciando coleta ao longo da rota com {len(route)} pontos...")
        
        for i, (x, y) in enumerate(route):
            print(f"📍 Ponto {i+1}/{len(route)}: ({x:.1f}, {y:.1f})")
            
            # Coletar dados Wi-Fi
            wifi_data = self.collect_wifi_data(x, y)
            if wifi_data:
                # Enviar para o sistema
                self.send_sample(wifi_data)
            
            # Aguardar antes do próximo ponto
            if i < len(route) - 1:
                time.sleep(interval)
        
        print("✅ Coleta de rota concluída!")
        return True

def get_system_info():
    """Obtém informações do sistema para debug"""
    print("🖥️  Informações do Sistema:")
    print(f"   OS: {platform.system()} {platform.release()}")
    print(f"   Python: {platform.python_version()}")
    print(f"   Arquitetura: {platform.machine()}")
    
    # Verificar comandos Wi-Fi disponíveis
    wifi_commands = []
    
    if platform.system() == "Linux":
        # Linux (Raspberry Pi, Ubuntu, etc.)
        try:
            subprocess.run(["iw", "--version"], capture_output=True, check=True)
            wifi_commands.append("iw")
        except:
            pass
        
        try:
            subprocess.run(["nmcli", "--version"], capture_output=True, check=True)
            wifi_commands.append("nmcli")
        except:
            pass
    
    elif platform.system() == "Darwin":
        # macOS
        try:
            subprocess.run(["networksetup", "-listallhardwareports"], capture_output=True, check=True)
            wifi_commands.append("networksetup")
        except:
            pass
    
    elif platform.system() == "Windows":
        # Windows
        try:
            subprocess.run(["netsh", "wlan", "show", "interfaces"], capture_output=True, check=True)
            wifi_commands.append("netsh wlan")
        except:
            pass
    
    print(f"   Comandos Wi-Fi disponíveis: {', '.join(wifi_commands) if wifi_commands else 'Nenhum'}")

def example_usage():
    """Exemplo de uso do coletor"""
    print("🤖 Exemplo de Integração com Robô Wi-Fi")
    print("="*50)
    print()
    
    # Mostrar informações do sistema
    get_system_info()
    print()
    
    # Criar coletor
    collector = WiFiRobotCollector()
    
    # Cenário de exemplo (galpão pequeno)
    scenario = {
        "name": "Galpão Pequeno",
        "width": 20,
        "height": 15,
        "walls": [
            {"x1": 8, "y1": 5, "x2": 15, "y2": 12, "loss_db": 8}
        ],
        "aps": [
            {"name": "AP1", "x": 3, "y": 12, "tx_dbm": 18, "band": "2.4", "channel": 1},
            {"name": "AP2", "x": 17, "y": 3, "tx_dbm": 18, "band": "5", "channel": 36}
        ],
        "route": [
            [2, 13],    # Início
            [6, 10],    # Meio
            [12, 7],    # Meio
            [18, 5],    # Fim
            [10, 2]     # Volta
        ]
    }
    
    print("🏗️  Criando cenário...")
    if collector.create_scenario(**scenario):
        print("✅ Cenário criado com sucesso!")
        
        print("\n🔄 Coletando dados ao longo da rota...")
        collector.collect_route_data(scenario["route"], interval=1.0)
        
        print("\n📊 Dados coletados e enviados para o sistema!")
        print("🌐 Acesse http://localhost:8000 para visualizar os resultados")
    else:
        print("❌ Falha ao criar cenário")

def simulate_real_robot():
    """Simula um robô real coletando dados"""
    print("\n🤖 Simulando Robô Real")
    print("="*30)
    
    # Simular movimento do robô
    positions = [
        (5, 10), (8, 8), (12, 6), (15, 4), (18, 2),
        (16, 5), (13, 8), (10, 10), (7, 12), (4, 14)
    ]
    
    collector = WiFiRobotCollector()
    
    # Cenário simples
    simple_scenario = {
        "name": "Simulação Robô",
        "width": 25,
        "height": 20,
        "walls": [],
        "aps": [
            {"name": "AP_Central", "x": 12, "y": 10, "tx_dbm": 20, "band": "5", "channel": 40}
        ],
        "route": positions
    }
    
    if collector.create_scenario(**simple_scenario):
        print("✅ Cenário de simulação criado")
        collector.collect_route_data(positions, interval=0.5)
    else:
        print("❌ Falha na simulação")

if __name__ == "__main__":
    print("🚀 Exemplo de Integração Wi-Fi Robot Simulator")
    print()
    
    # Exemplo básico
    example_usage()
    
    # Simulação de robô real
    simulate_real_robot()
    
    print("\n🎯 Para usar com robôs reais:")
    print("1. Instale as dependências: pip install requests")
    print("2. Modifique collect_wifi_data() para usar comandos reais")
    print("3. Integre com seu sistema de localização (odometria, SLAM, etc.)")
    print("4. Configure intervalos de coleta apropriados")
    print("5. Implemente tratamento de erros robusto")
    print("6. Adicione logging e monitoramento")
