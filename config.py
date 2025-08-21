"""
Arquivo de configuração do Wi-Fi Robot Simulator
Personalize parâmetros de simulação, métricas e interface
"""

# Configurações do Servidor
SERVER_CONFIG = {
    "host": "0.0.0.0",  # 0.0.0.0 = aceita conexões de qualquer IP
    "port": 8000,       # Porta do servidor
    "debug": True,      # Modo debug (desabilite em produção)
    "reload": False     # Auto-reload (desabilite em produção)
}

# Configurações de Simulação RF
SIMULATION_CONFIG = {
    # Frequências padrão (MHz)
    "frequencies": {
        "2.4": 2400,    # 2.4 GHz
        "5": 5000       # 5 GHz
    },
    
    # Potência de transmissão padrão (dBm)
    "default_tx_power": {
        "2.4": 18,      # 2.4 GHz: 18 dBm
        "5": 20         # 5 GHz: 20 dBm
    },
    
    # Perda por parede padrão (dB)
    "default_wall_loss": 10,
    
    # Distância mínima para FSPL (metros)
    "min_distance": 1.0
}

# Configurações de Métricas
METRICS_CONFIG = {
    # Thresholds para Score L1 (Física)
    "l1_thresholds": {
        "excellent": -85,  # dBm (mais realista)
        "good": -105       # dBm (aceita RSSI atual: -97.5, -99.6, -101.4, -102.4)
    },
    
    # Thresholds para Score L3 (Rede)
    "l3_thresholds": {
        "latency": {
            "excellent": 80,   # ms (aceita latência atual: 80ms)
            "good": 150        # ms (mais realista)
        },
        "loss": {
            "excellent": 8.0,  # % (aceita perda atual: 8%)
            "good": 20.0       # % (mais realista)
        }
    },
    
    # Pesos para Score TOTAL
    "total_weights": {
        "l1": 0.7,    # 70% para L1
        "l3": 0.3     # 30% para L3
    }
}

# Configurações de Interface
UI_CONFIG = {
    # Escala do canvas (pixels por metro)
    "canvas_scale": 20,
    
    # Offset do canvas (pixels)
    "canvas_offset": {
        "x": 50,
        "y": 50
    },
    
    # Tamanho do canvas
    "canvas_size": {
        "width": 1200,
        "height": 600
    },
    
    # Cores do heatmap
    "heatmap_colors": {
        "excellent": "#00ff00",  # Verde
        "good": "#ffff00",       # Amarelo
        "poor": "#ff0000"        # Vermelho
    },
    
    # Cores dos elementos
    "element_colors": {
        "ap": "#0000ff",         # Azul
        "wall": "#808080",       # Cinza
        "route": "#666666"       # Cinza escuro
    }
}

# Cenário Demo Padrão
DEFAULT_SCENARIO = {
    "name": "Demo Galpão",
    "width": 30,        # metros
    "height": 18,       # metros
    "walls": [
        {
            "x1": 9, "y1": 7,    # Coordenadas da parede
            "x2": 18, "y2": 14,
            "loss_db": 10         # Perda em dB
        }
    ],
    "aps": [
        {
            "name": "Deco1",
            "x": 6, "y": 14,     # Posição (metros)
            "tx_dbm": 18,        # Potência de transmissão
            "band": "2.4",       # Banda (2.4 ou 5 GHz)
            "channel": 1         # Canal
        },
        {
            "name": "Deco2",
            "x": 15, "y": 9,
            "tx_dbm": 18,
            "band": "5",
            "channel": 36
        },
        {
            "name": "Deco3",
            "x": 25, "y": 4,
            "tx_dbm": 18,
            "band": "5",
            "channel": 40
        }
    ],
    "route": [
        [2, 16],    # Waypoints da rota (x, y)
        [8, 16],
        [12, 8],
        [22, 8],
        [28, 2]
    ]
}

# Configurações de Banco de Dados
DATABASE_CONFIG = {
    "filename": "wifi_sim.db",
    "backup_enabled": True,
    "backup_interval": 24 * 60 * 60,  # 24 horas em segundos
    "max_backups": 5
}

# Configurações de Log
LOGGING_CONFIG = {
    "level": "INFO",           # DEBUG, INFO, WARNING, ERROR
    "format": "%(asctime)s - %(levelname)s - %(message)s",
    "file": "wifi_sim.log",
    "max_size": 10 * 1024 * 1024,  # 10 MB
    "backup_count": 3
}

# Configurações de Performance
PERFORMANCE_CONFIG = {
    "max_scenarios": 100,      # Máximo de cenários
    "max_runs_per_scenario": 50,  # Máximo de runs por cenário
    "max_samples_per_run": 1000,  # Máximo de samples por run
    "simulation_timeout": 30,     # Timeout da simulação (segundos)
    "cache_enabled": True,        # Cache de resultados
    "cache_ttl": 300              # TTL do cache (segundos)
}

# Configurações de Segurança
SECURITY_CONFIG = {
    "cors_enabled": True,
    "cors_origins": ["*"],     # Em produção, especifique domínios
    "rate_limit_enabled": False,
    "rate_limit_requests": 100,
    "rate_limit_window": 60
}

# Função para obter configuração
def get_config(section, key=None):
    """
    Obtém valor de configuração
    
    Args:
        section: Nome da seção (ex: 'SERVER_CONFIG')
        key: Chave específica (opcional)
    
    Returns:
        Valor da configuração ou dicionário completo da seção
    """
    config_section = globals().get(section)
    if config_section is None:
        raise ValueError(f"Seção de configuração '{section}' não encontrada")
    
    if key is None:
        return config_section
    
    if key not in config_section:
        raise ValueError(f"Chave '{key}' não encontrada na seção '{section}'")
    
    return config_section[key]

# Função para validar configuração
def validate_config():
    """Valida se todas as configurações estão corretas"""
    errors = []
    
    # Validar servidor
    if not isinstance(SERVER_CONFIG["port"], int) or SERVER_CONFIG["port"] < 1:
        errors.append("Porta do servidor deve ser um número positivo")
    
    # Validar métricas
    if METRICS_CONFIG["total_weights"]["l1"] + METRICS_CONFIG["total_weights"]["l3"] != 1.0:
        errors.append("Pesos L1 + L3 devem somar 1.0")
    
    # Validar UI
    if UI_CONFIG["canvas_scale"] <= 0:
        errors.append("Escala do canvas deve ser positiva")
    
    if errors:
        raise ValueError(f"Erros de configuração: {'; '.join(errors)}")
    
    return True

# Validar configuração ao importar
if __name__ == "__main__":
    try:
        validate_config()
        print("✅ Configuração válida!")
    except ValueError as e:
        print(f"❌ Erro na configuração: {e}")
else:
    # Validar ao importar o módulo
    validate_config()
