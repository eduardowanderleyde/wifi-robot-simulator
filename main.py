from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import sqlite3
import json
import math
from datetime import datetime
import uuid
import config
import logging
import sys

# Configurar logging detalhado
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('debug.log')
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Wi-Fi Robot Simulator", version="1.0.0")

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.SECURITY_CONFIG["cors_origins"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelos Pydantic
class Wall(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    loss_db: float

class AP(BaseModel):
    name: str
    x: float
    y: float
    tx_dbm: float
    band: str
    channel: int

class Scenario(BaseModel):
    name: str
    width: float
    height: float
    walls: List[Wall]
    aps: List[AP]
    route: List[List[float]]

class APOverride(BaseModel):
    name: str
    x: float
    y: float

class SimulationRequest(BaseModel):
    scenario_id: str
    aps_override: Optional[List[APOverride]] = None

# Gerenciador de conexões SQLite
import threading
from contextlib import contextmanager

# Lock para operações de banco
db_lock = threading.Lock()

@contextmanager
def get_db_connection():
    """Context manager para conexões SQLite com tratamento de lock"""
    conn = None
    try:
        with db_lock:
            conn = sqlite3.connect('wifi_sim.db', timeout=20.0)
            conn.execute('PRAGMA journal_mode=WAL')  # Write-Ahead Logging
            conn.execute('PRAGMA synchronous=NORMAL')  # Melhor performance
            conn.execute('PRAGMA cache_size=10000')  # Cache maior
            yield conn
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            conn.close()

# Inicializar banco SQLite
def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scenario (
                id TEXT PRIMARY KEY,
                name TEXT,
                width REAL,
                height REAL,
                walls_json TEXT,
                aps_json TEXT,
                route_json TEXT,
                created_at TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS run (
                id TEXT PRIMARY KEY,
                scenario_id TEXT,
                source TEXT,
                created_at TIMESTAMP,
                FOREIGN KEY (scenario_id) REFERENCES scenario (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sample (
                id TEXT PRIMARY KEY,
                run_id TEXT,
                t INTEGER,
                x REAL,
                y REAL,
                rssi_dbm REAL,
                lat_ms REAL,
                loss_pct REAL,
                bssid TEXT,
                score_l1 REAL,
                score_l3 REAL,
                score_total REAL,
                FOREIGN KEY (run_id) REFERENCES run (id)
            )
        ''')
        
        conn.commit()

# Simulador RF
def calculate_rssi(ap_x: float, ap_y: float, point_x: float, point_y: float, 
                   tx_dbm: float, walls: List[Wall]) -> float:
    """Calcula RSSI considerando FSPL e perdas por paredes"""
    # Distância em metros
    distance = math.sqrt((ap_x - point_x)**2 + (ap_y - point_y)**2)
    
    # FSPL (Free Space Path Loss) - modelo simplificado
    if distance < 1:
        distance = 1
    
    # FSPL = 20 * log10(freq) + 20 * log10(distance) + 32.44
    # Para 2.4 GHz: freq = 2400 MHz
    # Para 5 GHz: freq = 5000 MHz
    freq_mhz = 2400 if "2.4" in str(tx_dbm) else 5000
    fspl = 20 * math.log10(freq_mhz) + 20 * math.log10(distance) + 32.44
    
    # RSSI base
    rssi = tx_dbm - fspl
    
    # Perdas por paredes
    for wall in walls:
        if line_intersects_rectangle(point_x, point_y, ap_x, ap_y, 
                                   wall["x1"], wall["y1"], wall["x2"], wall["y2"]):
            rssi -= wall["loss_db"]
    
    return rssi

def line_intersects_rectangle(x1: float, y1: float, x2: float, y2: float,
                             rx1: float, ry1: float, rx2: float, ry2: float) -> bool:
    """Verifica se linha entre dois pontos cruza um retângulo"""
    # Simplificado: verifica se ambos pontos estão em lados opostos do retângulo
    # ou se a linha cruza o retângulo
    return not (x1 < rx1 and x2 < rx1 or x1 > rx2 and x2 > rx2 or
                y1 < ry1 and y2 < ry1 or y1 > ry2 and y2 > ry2)

def calculate_metrics(rssi: float) -> Dict[str, float]:
    """Calcula métricas L1, L3 e score total baseado no RSSI"""
    # Score L1 (Física)
    l1_thresholds = config.METRICS_CONFIG["l1_thresholds"]
    if rssi < l1_thresholds["good"]:
        score_l1 = 1.0
    elif rssi < l1_thresholds["excellent"]:
        score_l1 = 0.5
    else:
        score_l1 = 0.0
    
    # Latência simulada baseada no RSSI
    if rssi > -50:
        lat_ms = 12.0
    elif rssi > -60:
        lat_ms = 25.0
    elif rssi > -70:
        lat_ms = 45.0
    else:
        lat_ms = 80.0
    
    # Perda simulada
    if rssi < -70:
        loss_pct = 8.0
    elif rssi < -60:
        loss_pct = 3.0
    else:
        loss_pct = 0.5
    
    # Score L3 (Rede)
    l3_thresholds = config.METRICS_CONFIG["l3_thresholds"]
    if lat_ms > l3_thresholds["latency"]["good"] or loss_pct > l3_thresholds["loss"]["good"]:
        score_l3 = 1.0
    elif lat_ms > l3_thresholds["latency"]["excellent"] or loss_pct > l3_thresholds["loss"]["excellent"]:
        score_l3 = 0.5
    else:
        score_l3 = 0.0
    
    # Score total
    weights = config.METRICS_CONFIG["total_weights"]
    score_total = weights["l1"] * score_l1 + weights["l3"] * score_l3
    
    return {
        "lat_ms": lat_ms,
        "loss_pct": loss_pct,
        "score_l1": score_l1,
        "score_l3": score_l3,
        "score_total": score_total
    }

def simulate_run(scenario_id: str, aps_override: Optional[List[APOverride]] = None) -> str:
    """Executa simulação completa e retorna run_id"""
    logger.info(f"Iniciando simulação para cenário: {scenario_id}")
    logger.info(f"APs override: {aps_override}")
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Buscar cenário
        cursor.execute('SELECT * FROM scenario WHERE id = ?', (scenario_id,))
        scenario_data = cursor.fetchone()
        if not scenario_data:
            logger.error(f"Cenário {scenario_id} não encontrado")
            raise HTTPException(status_code=404, detail="Cenário não encontrado")
        
        logger.info(f"Cenário encontrado: {scenario_data[1]} (ID: {scenario_data[0]})")
        
        # Parse dados do cenário
        walls = json.loads(scenario_data[4])
        aps = json.loads(scenario_data[5])
        route = json.loads(scenario_data[6])
        
        logger.info(f"Walls: {len(walls)} paredes")
        logger.info(f"APs: {len(aps)} pontos de acesso")
        logger.info(f"Route: {len(route)} pontos na rota")
        
        # Aplicar overrides nos APs
        if aps_override:
            logger.info("Aplicando override de APs")
            for override in aps_override:
                for ap in aps:
                    if ap["name"] == override.name:
                        ap["x"] = override.x
                        ap["y"] = override.y
                        logger.info(f"AP {override.name} movido para ({override.x}, {override.y})")
                        break
        
        # Criar run
        run_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO run (id, scenario_id, source, created_at)
            VALUES (?, ?, ?, ?)
        ''', (run_id, scenario_id, "simulation", datetime.now().isoformat()))
        
        logger.info(f"Run criado: {run_id}")
        
        # Simular cada ponto da rota
        for t, (x, y) in enumerate(route):
            logger.info(f"Simulando ponto {t+1}/{len(route)}: ({x}, {y})")
            
            # Encontrar melhor AP (maior RSSI)
            best_rssi = -100
            best_ap = None
            
            for ap in aps:
                try:
                    rssi = calculate_rssi(ap["x"], ap["y"], x, y, ap["tx_dbm"], walls)
                    logger.debug(f"AP {ap['name']}: pos=({ap['x']},{ap['y']}), RSSI={rssi:.1f}dBm")
                    if rssi > best_rssi:
                        best_rssi = rssi
                        best_ap = ap
                except Exception as e:
                    logger.error(f"Erro ao calcular RSSI para AP {ap['name']}: {e}")
                    continue
            
            if best_ap is None:
                logger.error(f"Nenhum AP válido encontrado para ponto ({x}, {y})")
                continue
                
            logger.info(f"Melhor AP: {best_ap['name']} com RSSI: {best_rssi:.1f} dBm")
            
            # Calcular métricas
            try:
                metrics = calculate_metrics(best_rssi)
                logger.debug(f"Métricas: L1={metrics['score_l1']}, L3={metrics['score_l3']}, TOTAL={metrics['score_total']}")
            except Exception as e:
                logger.error(f"Erro ao calcular métricas: {e}")
                continue
            
            # Salvar sample
            sample_id = str(uuid.uuid4())
            try:
                cursor.execute('''
                    INSERT INTO sample (id, run_id, t, x, y, rssi_dbm, lat_ms, loss_pct, 
                                      bssid, score_l1, score_l3, score_total)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (sample_id, run_id, t, x, y, best_rssi, metrics["lat_ms"], 
                      metrics["loss_pct"], best_ap["name"], metrics["score_l1"], 
                      metrics["score_l3"], metrics["score_total"]))
                logger.debug(f"Sample {sample_id} salvo com sucesso")
            except Exception as e:
                logger.error(f"Erro ao salvar sample: {e}")
                continue
        
        conn.commit()
        logger.info(f"Simulação concluída com sucesso. Run ID: {run_id}")
        return run_id

# Endpoints
@app.post("/scenario")
async def create_scenario(scenario: Scenario):
    """Cria um novo cenário"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        scenario_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO scenario (id, name, width, height, walls_json, aps_json, route_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (scenario_id, scenario.name, scenario.width, scenario.height,
              json.dumps([wall.model_dump() for wall in scenario.walls]),
              json.dumps([ap.model_dump() for ap in scenario.aps]),
              json.dumps(scenario.route),
              datetime.now().isoformat()))
        
        conn.commit()
        return {"scenario_id": scenario_id}

@app.post("/simulate")
async def simulate_scenario(request: SimulationRequest):
    """Executa simulação de um cenário"""
    logger.info(f"Recebida requisição de simulação: {request}")
    try:
        run_id = simulate_run(request.scenario_id, request.aps_override)
        logger.info(f"Simulação executada com sucesso. Run ID: {run_id}")
        return {"run_id": run_id}
    except Exception as e:
        logger.error(f"Erro na simulação: {e}", exc_info=True)
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/heatmap/{run_id}")
async def get_heatmap(run_id: str):
    """Retorna dados do heatmap para um run específico"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT t, x, y, rssi_dbm, lat_ms, loss_pct, bssid, score_l1, score_l3, score_total
            FROM sample WHERE run_id = ? ORDER BY t
        ''', (run_id,))
        
        samples = cursor.fetchall()
        
        if not samples:
            raise HTTPException(status_code=404, detail="Run não encontrado")
        
        points = []
        for sample in samples:
            points.append({
                "t": sample[0],
                "x": sample[1],
                "y": sample[2],
                "rssi": sample[3],
                "lat": sample[4],
                "loss": sample[5],
                "bssid": sample[6],
                "scores": {
                    "L1": sample[7],
                    "L3": sample[8],
                    "TOTAL": sample[9]
                }
            })
        
        return {"points": points}

@app.get("/scenarios")
async def list_scenarios():
    """Lista todos os cenários disponíveis"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, name, created_at FROM scenario ORDER BY created_at DESC')
        scenarios = cursor.fetchall()
        
        return [{"id": s[0], "name": s[1], "created_at": s[2]} for s in scenarios]

@app.get("/scenarios/{scenario_id}")
async def get_scenario(scenario_id: str):
    """Obtém detalhes completos de um cenário específico"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM scenario WHERE id = ?', (scenario_id,))
        scenario_data = cursor.fetchone()
        
        if not scenario_data:
            raise HTTPException(status_code=404, detail="Cenário não encontrado")
        
        # Parse dados do cenário
        walls = json.loads(scenario_data[4])
        aps = json.loads(scenario_data[5])
        route = json.loads(scenario_data[6])
        
        return {
            "id": scenario_data[0],
            "name": scenario_data[1],
            "width": scenario_data[2],
            "height": scenario_data[3],
            "walls": walls,
            "aps": aps,
            "route": route,
            "created_at": scenario_data[7]
        }

@app.get("/runs/{scenario_id}")
async def list_runs(scenario_id: str):
    """Lista todos os runs de um cenário"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, source, created_at FROM run WHERE scenario_id = ? ORDER BY created_at DESC', 
                       (scenario_id,))
        runs = cursor.fetchall()
        
        return [{"id": r[0], "source": r[1], "created_at": r[2]} for r in runs]

# Servir arquivo HTML estático
@app.get("/", response_class=HTMLResponse)
async def read_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

# Inicializar banco ao startup
@app.on_event("startup")
async def startup_event():
    init_db()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app, 
        host=config.SERVER_CONFIG["host"], 
        port=config.SERVER_CONFIG["port"],
        reload=config.SERVER_CONFIG["reload"]
    )
