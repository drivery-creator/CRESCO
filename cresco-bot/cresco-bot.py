import time
import sys

# =====================================================================
# 1. PARÁMETROS CRÍTICOS Y REGLAS DE AUTONOMÍA - CRESCO BOT
# =====================================================================
TIMEOUT_LIMIT = 600      # Límite estricto de 10 minutos en segundos
APALANCAMIENTO = 10      # Configuración de apalancamiento estándar
MARKET_PAIR = "BTCUSDT"

# Configuración del Trailing Stop Autónomo (En dólares fijos de BTC)
DISTANCIA_TRAILING = 150.0  # El Stop perseguirá al precio a $150 de distancia
PASO_MINIMO_RECALCULO = 10.0 # Solo actualiza el Stop si el precio avanza más de $10

# Variables de control de estado del software (Mono-Trade)
position_is_open = False
entry_time_timestamp = 0.0
precio_entrada = 0.0
lado_posicion = None        # "LONG" o "SHORT"

# Variables dinámicas de la posición activa
stop_loss_actual = 0.0
take_profit_actual = 0.0
mejor_precio_alcanzado = 0.0

def check_binance_market_price():
    """ Simulación de lectura del Binance Global Stream en tiempo real """
    return 63000.0  

def execute_market_close_order(motivo):
    """ Ejecuta la orden de salida inmediata a precio de mercado """
    print(f"\n[⚖️ GIMNASIO] CERRANDO POSICIÓN A MERCADO. Motivo: {motivo}")
    print("[⚙️ SISTEMA] Orden ejecutada. Posición liquidada exitosamente.")

def reset_trade_parameters():
    """ Restablece el entorno y activa de forma automática la escucha de Markov """
    global position_is_open, entry_time_timestamp, precio_entrada, lado_posicion
    global stop_loss_actual, take_profit_actual, mejor_precio_alcanzado
    position_is_open = False
    entry_time_timestamp = 0.0
    precio_entrada = 0.0
    lado_posicion = None
    stop_loss_actual = 0.0
    take_profit_actual = 0.0
    mejor_precio_alcanzado = 0.0
    print("[!] Sistema en escucha activa. Buscando nueva oportunidad fractal...\n")

# =====================================================================
# 2. BUCLE PRINCIPAL CON GESTIÓN DINÁMICA DE LA POSICIÓN
# =====================================================================
print("[*] Iniciando Cresco OS v2 - Autonomía Total (Timeout 10m + Trailing Stop)...")

try:
    while True:
        # Obtener precio del stream en tiempo real
        current_price = check_binance_market_price()
        
        # -------------------------------------------------------------
        # ESCENARIO A: EL BOT ESTÁ EN ESCUCHA ACTIVA (BUSCANDO ENTRADAS)
        # -------------------------------------------------------------
        if not position_is_open:
            # NOTA: Tu lógica de Markov aquí activa el trade
            pass
            
        # -------------------------------------------------------------
        # ESCENARIO B: EL BOT ESTÁ DENTRO DE UN TRADE (AUTONOMÍA EN ACCIÓN)
        # -------------------------------------------------------------
        else:
            # 1. SEGUIMIENTO AUTÓNOMO DEL STOP LOSS (TRAILING STOP)
            if lado_posicion == "LONG":
                if current_price > mejor_precio_alcanzado:
                    mejor_precio_alcanzado = current_price
                    nuevo_stop_teorico = current_price - DISTANCIA_TRAILING
                    if nuevo_stop_teorico > (stop_loss_actual + PASO_MINIMO_RECALCULO):
                        stop_loss_actual = nuevo_stop_teorico
                        print(f"[🚀 TRAILING LONG] El precio sube. Stop Loss asegurado sube a: ${stop_loss_actual:.2f}")

            elif lado_posicion == "SHORT":
                if current_price < mejor_precio_alcanzado:
                    mejor_precio_alcanzado = current_price
                    nuevo_stop_teorico = current_price + DISTANCIA_TRAILING
                    if nuevo_stop_teorico < (stop_loss_actual - PASO_MINIMO_RECALCULO):
                        stop_loss_actual = nuevo_stop_teorico
                        print(f"[📉 TRAILING SHORT] El precio baja. Stop Loss asegurado baja a: ${stop_loss_actual:.2f}")

            # 2. EVALUACIÓN DE SALIDAS EN TIEMPO REAL (PRECIO VS CRONÓMETRO)
            elapsed_time = time.time() - entry_time_timestamp
            
            # Criterio 1: Cierre por ejecución del Trailing Stop Asegurado
            if lado_posicion == "LONG" and current_price <= stop_loss_actual:
                execute_market_close_order(f"TRAILING STOP ALCANZADO (Ganancia Protegida a ${stop_loss_actual:.2f})")
                reset_trade_parameters()
                
            elif lado_posicion == "SHORT" and current_price >= stop_loss_actual:
                execute_market_close_order(f"TRAILING STOP ALCANZADO (Ganancia Protegida a ${stop_loss_actual:.2f})")
                reset_trade_parameters()

            # Criterio 2: Cierre por cumplimiento del Take Profit Objetivo
            elif lado_posicion == "LONG" and current_price >= take_profit_actual:
                execute_market_close_order(f"TAKE PROFIT ALCANZADO EN BLANCO a ${take_profit_actual:.2f}")
                reset_trade_parameters()
                
            elif lado_posicion == "SHORT" and current_price <= take_profit_actual:
                execute_market_close_order(f"TAKE PROFIT ALCANZADO EN BLANCO a ${take_profit_actual:.2f}")
                reset_trade_parameters()

            # Criterio 3: El Blindaje de Tiempo (EL TIMEOUT DE 10 MINUTOS)
            elif elapsed_time >= TIMEOUT_LIMIT:
                print("\n" + "="*70)
                print(f"[⏱️ TIMEOUT DETECTED] El trade acumuló {TIMEOUT_LIMIT // 60} minutos horizontal sin fuerza.")
                print("="*70)
                execute_market_close_order("TIMEOUT ALCANZADO (Falta de Momentum)")
                reset_trade_parameters()

        time.sleep(1)

except KeyboardInterrupt:
    print("\n[!] Algoritmo Cresco detenido manualmente.")
    sys.exit(0)
