from smart_core import SmartCore
import os
import time
from dotenv import load_dotenv
from sentinel import CoinbaseSentinel
from markov_gym import CrescoMarkovGym

env_path = "/app/config/.env"
load_dotenv(dotenv_path=env_path)

print("="*50)
print(" INICIALIZANDO ALGORITMO CRESCO BOT - MODO TESTNET ")
print("="*50)

mode = os.getenv("RUN_MODE", "TESTNET")
margin = float(os.getenv("INITIAL_MARGIN", "100"))
leverage = 10  # Forzado por seguridad

print(f"[*] Entorno de ejecución detectado: {mode}")
print(f"[*] Balance inicial configurado: {margin} USDT")
print(f"[*] Apalancamiento asignado por posición: {leverage}x")

# 1. Inicializar el Gimnasio de Markov
print("[*] Levantando Gimnasio de Simulación...")
gym = CrescoMarkovGym()
gym.configurar(balance_inicial=margin, apalancamiento=leverage)

# 2. Inicializar el Sentinel y redirigir los datos al Gimnasio
print("[*] Conectando flujos de datos...")
sentinel = CoinbaseSentinel()
sentinel.configurar("btcusdt")

# Sobrescribimos el método on_message del Sentinel en caliente para conectarlo al Gimnasio
def procesar_mercado(ws, message):
    import json
    try:
        data = json.loads(message)
        precio = data.get('c')
        if precio:
            precio_float = float(precio)
            gym.procesar_tick(precio_float)
    except Exception as e:
        pass

sentinel.on_message = procesar_mercado
sentinel.iniciar()

time.sleep(2)
print("="*50)
print("[!] Sistema en escucha activa y operando en el Gimnasio.")

while True:
    time.sleep(1)
