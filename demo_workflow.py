#!/usr/bin/env python3
"""
Demonstração completa do workflow do Wi-Fi Robot Simulator
Mostra todo o processo: criar cenário → simular → analisar → otimizar
"""

import requests
import json
import time
from datetime import datetime

class WiFiSimulatorDemo:
    """Demonstração completa do sistema"""
    
    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url
        self.scenario_id = None
        self.runs = {}
        
    def create_demo_scenario(self):
        """Cria cenário demo com parede pequena"""
        print("🏗️  Criando cenário demo (parede pequena)...")
        
        scenario = {
            "name": "Demo - Parede Pequena",
            "width": 30,
            "height": 18,
            "walls": [
                {"x1": 9, "y1": 7, "x2": 18, "y2": 14, "loss_db": 8}
            ],
            "aps": [
                {"name": "Deco1", "x": 6, "y": 14, "tx_dbm": 18, "band": "2.4", "channel": 1},
                {"name": "Deco2", "x": 15, "y": 9, "tx_dbm": 18, "band": "5", "channel": 36},
                {"name": "Deco3", "x": 25, "y": 4, "tx_dbm": 18, "band": "5", "channel": 40}
            ],
            "route": [[2,16], [8,16], [12,8], [22,8], [28,2]]
        }
        
        try:
            response = requests.post(f"{self.api_url}/scenario", json=scenario)
            if response.status_code == 200:
                result = response.json()
                self.scenario_id = result["scenario_id"]
                print(f"✅ Cenário criado: {self.scenario_id}")
                return True
            else:
                print(f"❌ Erro ao criar cenário: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Erro na criação: {e}")
            return False
    
    def run_simulation(self, name: str, aps_override: list = None):
        """Executa uma simulação"""
        print(f"🔄 Executando simulação: {name}")
        
        request = {
            "scenario_id": self.scenario_id,
            "aps_override": aps_override or []
        }
        
        try:
            response = requests.post(f"{self.api_url}/simulate", json=request)
            if response.status_code == 200:
                result = response.json()
                run_id = result["run_id"]
                self.runs[name] = run_id
                print(f"✅ Simulação '{name}' executada: {run_id}")
                return run_id
            else:
                print(f"❌ Erro na simulação: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Erro na simulação: {e}")
            return None
    
    def get_heatmap_data(self, run_id: str):
        """Obtém dados do heatmap"""
        try:
            response = requests.get(f"{self.api_url}/heatmap/{run_id}")
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Erro ao obter heatmap: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Erro ao obter heatmap: {e}")
            return None
    
    def analyze_run(self, name: str, run_id: str):
        """Analisa um run específico"""
        print(f"📊 Analisando run: {name}")
        
        data = self.get_heatmap_data(run_id)
        if not data:
            return
        
        points = data["points"]
        
        # Calcular métricas
        scores_l1 = [p["scores"]["L1"] for p in points]
        scores_l3 = [p["scores"]["L3"] for p in points]
        scores_total = [p["scores"]["TOTAL"] for p in points]
        rssi_values = [p["rssi"] for p in points]
        lat_values = [p["lat"] for p in points]
        loss_values = [p["loss"] for p in points]
        
        # Estatísticas
        avg_score_total = sum(scores_total) / len(scores_total)
        avg_rssi = sum(rssi_values) / len(rssi_values)
        avg_lat = sum(lat_values) / len(lat_values)
        avg_loss = sum(loss_values) / len(loss_values)
        
        # Pontos problemáticos
        problem_points = [p for p in points if p["scores"]["TOTAL"] > 0.5]
        
        print(f"   📈 Score TOTAL médio: {avg_score_total:.3f}")
        print(f"   📶 RSSI médio: {avg_rssi:.1f} dBm")
        print(f"   ⏱️  Latência média: {avg_lat:.1f} ms")
        print(f"   📦 Perda média: {avg_loss:.1f}%")
        print(f"   ⚠️  Pontos problemáticos: {len(problem_points)}/{len(points)}")
        
        return {
            "avg_score_total": avg_score_total,
            "avg_rssi": avg_rssi,
            "avg_lat": avg_lat,
            "avg_loss": avg_loss,
            "problem_points": len(problem_points)
        }
    
    def compare_runs(self, run_a: str, run_b: str):
        """Compara dois runs"""
        print(f"🔍 Comparando: {run_a} vs {run_b}")
        
        if run_a not in self.runs or run_b not in self.runs:
            print("❌ Runs não encontrados")
            return
        
        data_a = self.get_heatmap_data(self.runs[run_a])
        data_b = self.get_heatmap_data(self.runs[run_b])
        
        if not data_a or not data_b:
            return
        
        # Calcular métricas para ambos
        metrics_a = self.analyze_run(run_a, self.runs[run_a])
        metrics_b = self.analyze_run(run_b, self.runs[run_b])
        
        if not metrics_a or not metrics_b:
            return
        
        print(f"\n📊 Comparação:")
        print(f"   Score TOTAL: {metrics_a['avg_score_total']:.3f} → {metrics_b['avg_score_total']:.3f}")
        print(f"   RSSI: {metrics_a['avg_rssi']:.1f} → {metrics_b['avg_rssi']:.1f} dBm")
        print(f"   Latência: {metrics_a['avg_lat']:.1f} → {metrics_b['avg_lat']:.1f} ms")
        print(f"   Perda: {metrics_a['avg_loss']:.1f} → {metrics_b['avg_loss']:.1f}%")
        print(f"   Problemas: {metrics_a['problem_points']} → {metrics_b['problem_points']}")
        
        # Calcular melhoria
        score_improvement = metrics_a['avg_score_total'] - metrics_b['avg_score_total']
        if score_improvement > 0:
            print(f"   🎉 Melhoria no score: +{score_improvement:.3f}")
        elif score_improvement < 0:
            print(f"   📉 Piora no score: {score_improvement:.3f}")
        else:
            print(f"   ➡️  Score inalterado")
    
    def run_complete_demo(self):
        """Executa demonstração completa"""
        print("🚀 DEMONSTRAÇÃO COMPLETA - Wi-Fi Robot Simulator")
        print("=" * 60)
        print()
        
        # 1. Criar cenário
        if not self.create_demo_scenario():
            return
        
        print()
        
        # 2. Simulação inicial (parede pequena)
        run1 = self.run_simulation("Parede Pequena")
        if not run1:
            return
        
        print()
        
        # 3. Analisar resultado inicial
        self.analyze_run("Parede Pequena", run1)
        
        print()
        
        # 4. Simulação com parede maior
        print("🏗️  Testando cenário com parede maior...")
        run2 = self.run_simulation("Parede Grande", [
            {"name": "Deco2", "x": 15, "y": 9, "loss_db": 15}  # Parede maior
        ])
        if not run2:
            return
        
        print()
        
        # 5. Analisar segundo resultado
        self.analyze_run("Parede Grande", run2)
        
        print()
        
        # 6. Comparar resultados
        self.compare_runs("Parede Pequena", "Parede Grande")
        
        print()
        
        # 7. Otimização: mover AP2
        print("🔧 Otimizando: movendo AP2 para melhor posição...")
        run3 = self.run_simulation("AP2 Otimizado", [
            {"name": "Deco2", "x": 19, "y": 11}  # Posição otimizada
        ])
        if not run3:
            return
        
        print()
        
        # 8. Analisar otimização
        self.analyze_run("AP2 Otimizado", run3)
        
        print()
        
        # 9. Comparar otimização
        self.compare_runs("Parede Grande", "AP2 Otimizado")
        
        print()
        print("🎉 Demonstração concluída!")
        print(f"🌐 Acesse {self.api_url} para ver os resultados no mapa")
        print(f"📊 {len(self.runs)} simulações executadas e comparadas")

def main():
    """Função principal"""
    print("🤖 Demonstração do Wi-Fi Robot Simulator")
    print()
    
    # Verificar se servidor está rodando
    try:
        response = requests.get("http://localhost:8000", timeout=5)
        if response.status_code != 200:
            print("❌ Servidor não está respondendo corretamente")
            print("💡 Execute 'python main.py' primeiro")
            return
    except:
        print("❌ Servidor não está rodando")
        print("💡 Execute 'python main.py' primeiro")
        return
    
    print("✅ Servidor detectado e funcionando!")
    print()
    
    # Executar demonstração
    demo = WiFiSimulatorDemo()
    demo.run_complete_demo()

if __name__ == "__main__":
    main()
