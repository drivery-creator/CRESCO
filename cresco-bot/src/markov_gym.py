import os
import time
from smart_core import SmartCore
from telegram_notifier import TelegramNotifier

class CrescoMarkovGym:
    def __init__(self):
        self.smart_core = SmartCore()
        self.balance = 100.0
        self.billetera_spot_simulada = 0.0
        self.apalancamiento = 10
        self.posicion_abierta = False
        self.precio_entrada = 0.0
        self.tipo_posicion = ""
        self.cantidad_contratos = 0.0
        self.conteo_trades = 0
        self.historial_precios = []
        self.max_historial = 100
        
        # === NUEVAS VARIABLES PARA AUTONOMÍA Y BLINDAJE ===
        self.TIMEOUT_LIMIT = 600       # Límite estricto de 10 minutos (en segundos)
        self.entry_time_timestamp = 0.0 # Guardará el microsegundo exacto de la entrada
        
        self.DISTANCIA_TRAILING = 150.0 # El Stop perseguirá al precio a $150 de distancia
        self.stop_loss_actual = 0.0    # Nivel de stop dinámico que se irá moviendo
        self.mejor_precio_alcanzado = 0.0 # Registro para saber si el mercado se mueve a favor
        
        # Inicialización directa y obligatoria del Notificador de Telegram
        try:
            self.notifier = TelegramNotifier()
            print("[📢 TELEGRAM] Conector de alertas vinculado exitosamente al Gimnasio.")
        except Exception as e:
            print(f"[⚠️ TELEGRAM ERROR] No se pudo inicializar TelegramNotifier: {e}")
            self.notifier = None

    def configurar(self, balance_inicial=100.0, apalancamiento=10):
        self.balance = balance_inicial
        self.apalancamiento = apalancamiento
        self.smart_core.capital_trabajo_futuros = balance_inicial
        print(f"[Gimnasio] Entorno inicializado. Capital de Trabajo en Futuros: {self.balance} USDT.")

    def procesar_tick(self, precio_actual):
        self.historial_precios.append(precio_actual)
        if len(self.historial_precios) > self.max_historial:
            self.historial_precios.pop(0)
            
        if len(self.historial_precios) < 5:
            return

        cambios = [self.historial_precios[i] - self.historial_precios[i-1] for i in range(1, len(self.historial_precios))]
        subidas = sum(1 for c in cambios if c > 0)
        bajadas = sum(1 for c in cambios if c < 0)
        total = len(cambios)
        
        prob_subir = subidas / total if total > 0 else 0
        prob_bajar = bajadas / total if total > 0 else 0

        # -------------------------------------------------------------
        # ESCENARIO A: BUSCANDO ENTRADAS (ESCUCHA ACTIVA MARKOV)
        # -------------------------------------------------------------
        if not self.posicion_abierta:
            if prob_subir > 0.65 and self.smart_core.validar_fractal_historico(self.historial_precios):
                self.precio_entrada = precio_actual
                self.posicion_abierta = True
                self.tipo_posicion = "LONG"
                self.cantidad_contratos = (self.balance * self.apalancamiento) / precio_actual
                
                # Inicialización del sistema de control de riesgo autónomo
                self.entry_time_timestamp = time.time()
                self.mejor_precio_alcanzado = precio_actual
                self.stop_loss_actual = self.smart_core.calcular_stop_protegido(self.tipo_posicion, self.precio_entrada)
                
                print(f"\n[🚀 MARKOV - LONG] Probabilidad: {prob_subir:.2f} | Entrada: {self.precio_entrada} USDT | SL Inicial: {self.stop_loss_actual:.2f} USDT")
            
            elif prob_bajar > 0.65 and self.smart_core.validar_fractal_historico(self.historial_precios):
                self.precio_entrada = precio_actual
                self.posicion_abierta = True
                self.tipo_posicion = "SHORT"
                self.cantidad_contratos = (self.balance * self.apalancamiento) / precio_actual
                
                # Inicialización del sistema de control de riesgo autónomo
                self.entry_time_timestamp = time.time()
                self.mejor_precio_alcanzado = precio_actual
                self.stop_loss_actual = self.smart_core.calcular_stop_protegido(self.tipo_posicion, self.precio_entrada)
                
                print(f"\n[📉 MARKOV - SHORT] Probabilidad: {prob_bajar:.2f} | Entrada: {self.precio_entrada} USDT | SL Inicial: {self.stop_loss_actual:.2f} USDT")
        
        # -------------------------------------------------------------
        # ESCENARIO B: DENTRO DEL TRADE (AUTONOMÍA EN ACCIÓN)
        # -------------------------------------------------------------
        else:
            # 1. SEGUIMIENTO DINÁMICO AUTÓNOMO (TRAILING STOP)
            if self.tipo_posicion == "LONG":
                if precio_actual > self.mejor_precio_alcanzado:
                    self.mejor_precio_alcanzado = precio_actual
                    nuevo_stop_teorico = precio_actual - self.DISTANCIA_TRAILING
                    # Si el nuevo stop teórico sube y protege más, actualizamos
                    if nuevo_stop_teorico > self.stop_loss_actual:
                        self.stop_loss_actual = nuevo_stop_teorico
                        print(f"[🚀 TRAILING LONG] Asegurando ganancias. Nuevo Stop Loss: {self.stop_loss_actual:.2f} USDT")

            elif self.tipo_posicion == "SHORT":
                if precio_actual < self.mejor_precio_alcanzado:
                    self.mejor_precio_alcanzado = precio_actual
                    nuevo_stop_teorico = precio_actual + self.DISTANCIA_TRAILING
                    # Si el nuevo stop teórico baja y protege más en Short, actualizamos
                    if nuevo_stop_teorico < self.stop_loss_actual:
                        self.stop_loss_actual = nuevo_stop_teorico
                        print(f"[📉 TRAILING SHORT] Asegurando ganancias. Nuevo Stop Loss: {self.stop_loss_actual:.2f} USDT")

            # 2. EVALUACIÓN DE SALIDAS INTELIGENTES (PRECIO VS CRONÓMETRO)
            elapsed_time = time.time() - self.entry_time_timestamp
            
            luz_verde_profit, _ = self.smart_core.verificar_salida_inteligente(
                self.tipo_posicion, self.precio_entrada, precio_actual, self.cantidad_contratos
            )

            # --- CRITERIO 1: EVALUACIÓN PARA ENTRADAS LONG ---
            if self.tipo_posicion == "LONG":
                if luz_verde_profit:
                    self.cerrar_trade(precio_actual, "PROFIT ✅")
                elif precio_actual <= self.stop_loss_actual:
                    print('❌ STOP DINÁMICO ALCANZADO: Protegiendo balance / capital.')
                    self.historial_precios = []
                    self.cerrar_trade(precio_actual, "STOP ❌")
                elif elapsed_time >= self.TIMEOUT_LIMIT:
                    print(f'\n⏱️ TIMEOUT DETECTED: Operación superó los {self.TIMEOUT_LIMIT // 60} minutos horizontal sin fuerza.')
                    self.historial_precios = []
                    self.cerrar_trade(precio_actual, "TIMEOUT ⏱️")
                    
            # --- CRITERIO 2: EVALUACIÓN PARA ENTRADAS SHORT ---
            elif self.tipo_posicion == "SHORT":
                if luz_verde_profit:
                    self.cerrar_trade(precio_actual, "PROFIT ✅")
                elif precio_actual >= self.stop_loss_actual:
                    print('❌ STOP DINÁMICO ALCANZADO: Protegiendo balance / capital.')
                    self.historial_precios = []
                    self.cerrar_trade(precio_actual, "STOP ❌")
                elif elapsed_time >= self.TIMEOUT_LIMIT:
                    print(f'\n⏱️ TIMEOUT DETECTED: Operación superó los {self.TIMEOUT_LIMIT // 60} minutos horizontal sin fuerza.')
                    self.historial_precios = []
                    self.cerrar_trade(precio_actual, "TIMEOUT ⏱️")

    def cerrar_trade(self, precio_cierre, resultado):
        self.conteo_trades += 1
        porcentaje_cambio = (precio_cierre - self.precio_entrada) / self.precio_entrada
        if self.tipo_posicion == "SHORT":
            porcentaje_cambio = -porcentaje_cambio
            
        ganancia_neta = self.balance * porcentaje_cambio * self.apalancamiento
        valor_posicion = self.cantidad_contratos * self.precio_entrada
        comisiones = valor_posicion * 0.0006 * 2
        ganancia_neta -= comisiones
        
        self.balance += ganancia_neta
        self.posicion_abierta = False
        
        log_msg = f"[⚖️ GIMNASIO] Trade #{self.conteo_trades} Cerrado ({resultado}) | Cierre: {precio_cierre} USDT | Ganancia Net: {ganancia_neta:.4f} USDT | Balance Futuros: {self.balance:.2f} USDT"
        print(log_msg)
        
        # PROCESO DE COSECHA SIMULADA (Mantiene el balance de entrenamiento limpio)
        tiene_excedente, monto_transferir = self.smart_core.evaluar_cosecha_ganancias(self.balance)
        if tiene_excedente and "PROFIT" in resultado:
            self.billetera_spot_simulada += monto_transferir
            self.balance -= monto_transferir
            print(f"[💰 COSECHA AUTOMÁTICA] Enviados {monto_transferir:.4f} USDT a la Billetera SPOT. Balance Futuros Restablecido a: {self.balance:.2f} USDT")

        # ENVÍO REAL DE ALERTAS DE TELEGRAM
        if self.notifier:
            telegram_msg = (
                f"🚀 *[CRESCO BOT] INFORME DE OPERACIÓN*\n\n"
                f"⚖️ *Trade #{self.conteo_trades} ({resultado})*\n"
                f"📈 *Estrategia:* {self.tipo_posicion} ({self.apalancamiento}x)\n"
                f"💵 *Precio Entrada:* {self.precio_entrada} USDT\n"
                f"📉 *Precio Cierre:* {precio_cierre} USDT\n"
                f"💰 *Ganancia Neta:* {ganancia_neta:.4f} USDT\n"
                f"🏦 *Balance Futuros:* {self.balance:.2f} USDT\n"
                f"🔒 *Bóveda Spot (Simulada):* {self.billetera_spot_simulada:.2f} USDT"
            )
            try:
                if hasattr(self.notifier, 'enviar_alerta'):
                    self.notifier.enviar_alerta(telegram_msg)
                elif hasattr(self.notifier, 'enviar_mensaje'):
                    self.notifier.enviar_mensaje(telegram_msg)
            except Exception as e:
                print(f"[⚠️ TELEGRAM NET] Error al despachar el mensaje: {e}")
