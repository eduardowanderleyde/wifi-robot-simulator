# 🚀 Início Rápido - Wi-Fi Robot Simulator

## ⚡ Execute em 3 passos

### 1. Instalação Automática
```bash
python install.py
```

### 2. Iniciar Sistema
```bash
python start.py
```

### 3. Acessar no Navegador
```
http://localhost:8000
```

## 🎯 O que você vai ver

- **Interface web** com mapa 2D interativo
- **3 APs** (pontos de acesso) posicionados no galpão
- **1 parede** causando perda de sinal
- **Rota** com 5 pontos de medição
- **Heatmap** colorido mostrando qualidade do sinal

## 🖱️ Como usar

1. **Clique em "Criar Cenário Demo"** - sistema cria automaticamente
2. **Arraste os APs** (triângulos azuis) para reposicioná-los
3. **Clique em "Simular"** - recalcula com novas posições
4. **Troque entre camadas** L1, L3 e TOTAL para ver diferentes métricas

## 🔧 Comandos úteis

```bash
# Instalar dependências manualmente
pip install -r requirements.txt

# Iniciar servidor diretamente
python main.py

# Testar API
python test_system.py

# Exemplo de integração com robô
python robot_integration_example.py
```

## 📱 Funcionalidades principais

- ✅ **Simulação RF realista** (FSPL + perdas por paredes)
- ✅ **Visualização 2D** com Canvas interativo
- ✅ **Métricas por camada** (L1, L3, TOTAL)
- ✅ **Drag & Drop** para reposicionar APs
- ✅ **Heatmap** colorido por qualidade do sinal
- ✅ **API REST** para integração com robôs
- ✅ **Banco SQLite** para armazenar dados

## 🌐 Endpoints da API

- `POST /scenario` - Criar cenário
- `POST /simulate` - Executar simulação
- `GET /heatmap/{run_id}` - Obter dados do heatmap
- `GET /scenarios` - Listar cenários
- `GET /runs/{scenario_id}` - Listar runs

## 🐛 Se algo der errado

### Erro: "Module not found"
```bash
pip install -r requirements.txt
```

### Erro: "Address already in use"
```bash
# Mude a porta em config.py
# Ou mate o processo na porta 8000
```

### Banco não inicializa
```bash
rm wifi_sim.db
python main.py
```

## 📚 Próximos passos

1. **Explore a interface** - arraste APs e veja mudanças
2. **Teste a API** - use `python test_system.py`
3. **Personalize** - edite `config.py` para suas necessidades
4. **Integre com robô** - veja `robot_integration_example.py`

## 🆘 Suporte

- **Documentação completa**: `README.md`
- **Configurações**: `config.py`
- **API Docs**: http://localhost:8000/docs (quando servidor estiver rodando)

---

**🎉 Pronto! Seu sistema Wi-Fi Robot Simulator está funcionando!**
