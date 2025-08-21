# 🌐 Wi-Fi Robot Simulator

Sistema completo de simulação Wi-Fi para robôs móveis com visualização 2D, métricas por camada e otimização de posicionamento de APs.

## ✨ Funcionalidades

- **Simulação RF Realista**: FSPL + perdas por paredes
- **Visualização 2D**: Canvas interativo com paredes, APs e rota
- **Métricas por Camada**: L1 (Física), L3 (Rede), TOTAL
- **Drag & Drop**: Reposicione APs arrastando no mapa
- **Heatmap**: Visualização colorida da qualidade do sinal
- **Comparação**: Antes vs. depois ao mover APs
- **API REST**: Endpoints para integração com robôs reais

## 🚀 Instalação Rápida

### Pré-requisitos
- Python 3.8+ (Mac, Windows, Linux)
- Navegador web moderno

### 1. Clone e instale dependências
```bash
git clone <seu-repo>
cd new-app-robot
pip install -r requirements.txt
```

### 2. Execute o servidor
```bash
python main.py
```

### 3. Acesse no navegador
```
http://localhost:8000
```

## 🧪 Testando o Sistema

Execute o script de teste para verificar se tudo está funcionando:

```bash
python test_system.py
```

## 📱 Como Usar

### 1. Criar Cenário Demo
- Clique em "Criar Cenário Demo"
- Sistema cria automaticamente um galpão com 3 APs e rota

### 2. Visualizar Mapa
- **Paredes**: Retângulos cinzas (perda de 10 dB)
- **APs**: Triângulos azuis (arrastáveis)
- **Rota**: Linha tracejada com pontos de medição
- **Heatmap**: Círculos coloridos por qualidade do sinal

### 3. Reposicionar APs
- Clique e arraste qualquer AP (triângulo azul)
- Botão "Simular" fica ativo
- Clique em "Simular" para recalcular

### 4. Analisar Métricas
- **L1 (Física)**: Baseado no RSSI
- **L3 (Rede)**: Baseado na latência e perda
- **TOTAL**: Combinação ponderada (70% L1 + 30% L3)

## 🔧 Arquitetura

### Backend (FastAPI + SQLite)
- **main.py**: Servidor principal com API REST
- **Simulador RF**: FSPL + perdas por paredes
- **Banco**: SQLite para cenários, runs e samples

### Frontend (HTML + Canvas)
- **index.html**: Interface web completa
- **Canvas 2D**: Renderização do mapa
- **JavaScript**: Lógica de interação e visualização

### Modelo de Dados
```sql
scenario(id, name, width, height, walls_json, aps_json, route_json)
run(id, scenario_id, source, created_at)
sample(id, run_id, t, x, y, rssi_dbm, lat_ms, loss_pct, bssid, scores)
```

## 📊 API Endpoints

### POST /scenario
Cria novo cenário
```json
{
  "name": "Galpão A",
  "width": 30,
  "height": 18,
  "walls": [{"x1": 9, "y1": 7, "x2": 18, "y2": 14, "loss_db": 10}],
  "aps": [{"name": "AP1", "x": 6, "y": 14, "tx_dbm": 18, "band": "2.4", "channel": 1}],
  "route": [[2,16], [8,16], [12,8]]
}
```

### POST /simulate
Executa simulação
```json
{
  "scenario_id": "uuid",
  "aps_override": [{"name": "AP2", "x": 19, "y": 11}]
}
```

### GET /heatmap/{run_id}
Retorna dados do heatmap
```json
{
  "points": [
    {
      "t": 0, "x": 2, "y": 16,
      "rssi": -64, "lat": 18, "loss": 0.4,
      "scores": {"L1": 0, "L3": 0.5, "TOTAL": 0.15}
    }
  ]
}
```

## 🎯 Métricas e Scores

### Score L1 (Física)
- **0.0**: RSSI ≥ -67 dBm (Excelente)
- **0.5**: RSSI -75 a -67 dBm (Regular)
- **1.0**: RSSI < -75 dBm (Ruim)

### Score L3 (Rede)
- **0.0**: Lat < 50ms e Perda < 1% (Excelente)
- **0.5**: Lat 50-100ms ou Perda 1-5% (Regular)
- **1.0**: Lat > 100ms ou Perda > 5% (Ruim)

### Score TOTAL
```
TOTAL = 0.7 × L1 + 0.3 × L3
```

## 🔬 Simulação RF

### FSPL (Free Space Path Loss)
```
FSPL = 20 × log10(freq_MHz) + 20 × log10(distance_m) + 32.44
```

### RSSI Final
```
RSSI = tx_dbm - FSPL - Σ(perdas_paredes)
```

### Perdas por Paredes
- Detecta interseção linha AP↔ponto com retângulo da parede
- Aplica perda configurável (ex: 10 dB)

## 🚀 Próximos Passos

### Fase 2: ns-3 Integration
- Simulação completa 802.11 com PHY/MAC
- Handover entre APs
- Métricas L2 (enlace) e L4 (transporte)

### Fase 3: Robot Integration
- Coleta real de dados Wi-Fi
- Localização por odometria/SLAM
- Upload automático de samples

### Fase 4: Optimization Engine
- Algoritmos de otimização de posicionamento
- Seleção automática de canais
- Sugestões de backhaul

## 🐛 Troubleshooting

### Erro: "Module not found"
```bash
pip install -r requirements.txt
```

### Erro: "Address already in use"
```bash
# Mude a porta no main.py
uvicorn.run(app, host="0.0.0.0", port=8001)
```

### Banco não inicializa
```bash
# Delete o arquivo e reinicie
rm wifi_sim.db
python main.py
```

## 📁 Estrutura do Projeto

```
new-app-robot/
├── main.py              # Servidor FastAPI
├── index.html           # Interface web
├── requirements.txt     # Dependências Python
├── test_system.py      # Script de teste
├── README.md           # Este arquivo
└── wifi_sim.db         # Banco SQLite (criado automaticamente)
```

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para detalhes.

## 🆘 Suporte

- **Issues**: Abra uma issue no GitHub
- **Documentação**: Consulte este README
- **API Docs**: Acesse http://localhost:8000/docs quando o servidor estiver rodando

---

**Desenvolvido para o projeto de robô Wi-Fi móvel** 🚀
# wifi-robot-simulator
