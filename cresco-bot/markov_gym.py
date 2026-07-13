import time

class CrescoMarkovGym:
    def configurar(self, balance_inicial=100.0, apalancamiento=20):
        # Parámetros del Gimnasio Financiero
        self.balance = balance_inicial
        self.apalancamiento = apalancamiento
        self.posicion_abierta = False
        self.tipo_posicion = None  # "LONG" o "SHORT"
        self.precio_entrada = 0.0
        self.conteo_trades = 0
        
        # Historial para Reglas de Markov
        self.historial_precios = []
        self.max_historial = 15  # Ticks para evaluar la matriz de transición
        
        print("[Gimnasio] Entorno de simulación inicializado. Objetivo: +50 trades/día.")

    def procesar_tick(self, precio_actual):
        self.historial_precios.append(precio_actual)
        if len(self.historial_precios) > self.max_historial:
            self.historial_precios.pop(0)
            
        # Necesitamos al menos 5 ticks para calcular la matriz de probabilidad
        if len(self.historial_precios) < 5:
            return

        # 1. Reglas de Markov: Calcular micro-tendencia probabilística
        cambios = [self.historial_precios[i] - self.historial_precios[i-1] for i in range(1, len(self.historial_precios))]
        subidas = sum(1 for c in cambios if c > 0)
        bajadas = sum(1 for c in cambios if c < 0)
        total = len(cambios)
        
        prob_subir = subidas / total if total > 0 else 0
        prob_bajar = bajadas / total if total > 0 else 0

        # 2. Herramientas de Piso y Techo Dinámicas (Micro-Soportes / Resistencias)
        # Definimos un umbral del 0.02% para scalping de alta frecuencia a 20x
        distancia_objetivo = 0.0002 
        techo = precio_actual * (1 + distancia_objetivo)
        piso = precio_actual * (1 - distance_objetivo if 'distance_objetivo' in locals() else distancia_objetivo) # Corrección interna de variable limpia
        techo = precio_actual * (1 + 0.0002)
        piso = precio_actual * (1 - 0.0002)

        # 3. Lógica de Ejecución (Microtransacciones en el Gimnasio)
        if not self.posicion_abierta:
            # Si la probabilidad de subida rompe el 65%, abrimos LONG
            if prob_subir > 0.65:
                self.precio_entrada = precio_actual
                self.posicion_abierta = True
                self.tipo_posicion = "LONG"
                print(f"\n[🚀 MARKOV - LONG] Probabilidad: {prob_subir:.2f} | Entrada: {self.precio_entrada} USDT")
            
            # Si la probabilidad de bajada rompe el 65%, abrimos SHORT
            elif prob_bajar > 0.65:
                self.precio_entrada = precio_actual
                self.posicion_abierta = True
                self.tipo_posicion = "SHORT"
                print(f"\n[📉 MARKOV - SHORT] Probabilidad: {prob_bajar:.2f} | Entrada: {self.precio_entrada} USDT")
        
        else:
            # Evaluar salidas inmediatas (Piso y Techo) para asegurar el profit
            if self.tipo_posicion == "LONG":
                if precio_actual >= self.precio_entrada * (1 + 0.00015): # Toca techo (Take Profit)
                    self.cerrar_trade(precio_actual, "PROFIT ✅")
                elif precio_actual <= self.precio_entrada * (1 - 0.00015): # Rompe piso (Stop Loss)
                    self.cerrar_trade(precio_actual, "STOP ❌")
                    
            elif self.tipo_posicion == "SHORT":
                if precio_actual <= self.precio_entrada * (1 - 0.00015): # Toca piso (Take Profit)
                    self.cerrar_trade(precio_actual, "PROFIT ✅")
                elif precio_actual >= self.precio_entrada * (1 + 0.00015): # Rompe techo (Stop Loss)
                    self.cerrar_trade(precio_actual, "STOP ❌")

    def cerrar_trade(self, precio_cierre, resultado):
        self.conteo_trades += 1

# Cálculo del rendimiento neto aplicando el apalancamiento de 20x
        porcentaje_cambio = (precio_cierre - self.precio_entrada) / self.precio_entrada
        if self.tipo_posicion == "SHORT":
            porcentaje_cambio = -porcentaje_cambio
            
        ganancia_neta = (self.balance * 0.1) * porcentaje_cambio * self.apalancamiento # Usamos el 10% del balance por micro-trade
        self.balance += ganancia_neta
        self.posicion_abierta = False
        
        print(f"[⚖️ GIMNASIO] Trade #{self.conteo_trades} Cerrado ({resultado}) | Cierre: {precio_cierre} USDT | Ganancia: {ganancia_neta:.4f} USDT | Balance Actual: {self.balance:.2f} USDT")
