#!/usr/bin/env python3
"""
Script de teste para o Wi-Fi Robot Simulator
Testa todos os endpoints da API
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_create_scenario():
    """Testa criação de cenário"""
    print("🧪 Testando criação de cenário...")
    
    scenario = {
        "name": "Teste Galpão",
        "width": 30,
        "height": 18,
        "walls": [
            {"x1": 9, "y1": 7, "x2": 18, "y2": 14, "loss_db": 10}
        ],
        "aps": [
            {"name": "AP1", "x": 6, "y": 14, "tx_dbm": 18, "band": "2.4", "channel": 1},
            {"name": "AP2", "x": 15, "y": 9, "tx_dbm": 18, "band": "5", "channel": 36},
            {"name": "AP3", "x": 25, "y": 4, "tx_dbm": 18, "band": "5", "channel": 40}
        ],
        "route": [[2,16], [8,16], [12,8], [22,8], [28,2]]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/scenario", json=scenario)
        if response.status_code == 200:
            result = response.json()
            scenario_id = result["scenario_id"]
            print(f"✅ Cenário criado com ID: {scenario_id}")
            return scenario_id
        else:
            print(f"❌ Erro ao criar cenário: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Erro na requisição: {e}")
        return None

def test_simulate(scenario_id):
    """Testa simulação"""
    print("🧪 Testando simulação...")
    
    request = {
        "scenario_id": scenario_id,
        "aps_override": [
            {"name": "AP2", "x": 19, "y": 11}
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/simulate", json=request)
        if response.status_code == 200:
            result = response.json()
            run_id = result["run_id"]
            print(f"✅ Simulação executada com ID: {run_id}")
            return run_id
        else:
            print(f"❌ Erro na simulação: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Erro na requisição: {e}")
        return None

def test_heatmap(run_id):
    """Testa obtenção do heatmap"""
    print("🧪 Testando heatmap...")
    
    try:
        response = requests.get(f"{BASE_URL}/heatmap/{run_id}")
        if response.status_code == 200:
            data = response.json()
            points = data["points"]
            print(f"✅ Heatmap obtido com {len(points)} pontos")
            
            # Mostrar alguns dados de exemplo
            if points:
                first_point = points[0]
                print(f"   Primeiro ponto: x={first_point['x']}, y={first_point['y']}")
                print(f"   RSSI: {first_point['rssi']:.1f} dBm")
                print(f"   Score TOTAL: {first_point['scores']['TOTAL']:.2f}")
            
            return True
        else:
            print(f"❌ Erro ao obter heatmap: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro na requisição: {e}")
        return False

def test_list_scenarios():
    """Testa listagem de cenários"""
    print("🧪 Testando listagem de cenários...")
    
    try:
        response = requests.get(f"{BASE_URL}/scenarios")
        if response.status_code == 200:
            scenarios = response.json()
            print(f"✅ {len(scenarios)} cenários encontrados")
            for scenario in scenarios:
                print(f"   - {scenario['name']} (ID: {scenario['id']})")
            return True
        else:
            print(f"❌ Erro ao listar cenários: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro na requisição: {e}")
        return False

def test_list_runs(scenario_id):
    """Testa listagem de runs"""
    print("🧪 Testando listagem de runs...")
    
    try:
        response = requests.get(f"{BASE_URL}/runs/{scenario_id}")
        if response.status_code == 200:
            runs = response.json()
            print(f"✅ {len(runs)} runs encontrados")
            for run in runs:
                print(f"   - {run['source']} em {run['created_at']}")
            return True
        else:
            print(f"❌ Erro ao listar runs: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro na requisição: {e}")
        return False

def main():
    """Executa todos os testes"""
    print("🚀 Iniciando testes do Wi-Fi Robot Simulator...")
    print(f"📍 URL base: {BASE_URL}")
    print()
    
    # Aguardar um pouco para o servidor inicializar
    print("⏳ Aguardando servidor inicializar...")
    time.sleep(2)
    
    # Teste 1: Criar cenário
    scenario_id = test_create_scenario()
    if not scenario_id:
        print("❌ Falha no teste de criação de cenário")
        return
    
    print()
    
    # Teste 2: Simular
    run_id = test_simulate(scenario_id)
    if not run_id:
        print("❌ Falha no teste de simulação")
        return
    
    print()
    
    # Teste 3: Obter heatmap
    if not test_heatmap(run_id):
        print("❌ Falha no teste de heatmap")
        return
    
    print()
    
    # Teste 4: Listar cenários
    if not test_list_scenarios():
        print("❌ Falha no teste de listagem de cenários")
        return
    
    print()
    
    # Teste 5: Listar runs
    if not test_list_runs(scenario_id):
        print("❌ Falha no teste de listagem de runs")
        return
    
    print()
    print("🎉 Todos os testes passaram com sucesso!")
    print(f"🌐 Acesse {BASE_URL} no seu navegador para usar a interface web")

if __name__ == "__main__":
    main()
