import json
import websocket
import threading

class CoinbaseSentinel:
    def configurar(self, symbol):
        self.symbol = symbol.lower()
        # Conexión directa a la red global de streaming de producción de Binance
        self.socket = f"wss://stream.binance.com:9443/ws/{self.symbol}@ticker"
        self.ws = None

    def on_message(self, ws, message):
        try:
            data = json.loads(message)
            precio = data.get('c')
            if precio:
                print(f"[Sentinel] {self.symbol.upper()} - Precio en Tiempo Real: {precio} USDT")
        except Exception as e:
            print(f"[-] Error procesando datos de WebSocket: {e}")

    def on_error(self, ws, error):
        print(f"[-] Alerta Sentinel (Error): {error}")

    def on_close(self, ws, close_status_code, close_msg):
        print("[!] Conexión cerrada. Reintentando...")

    def on_open(self, ws):
        print(f"[+] Canal abierto con éxito para {self.symbol.upper()} en Binance Global Stream.")

    def iniciar(self):
        self.ws = websocket.WebSocketApp(
            self.socket,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close
        )
        wst = threading.Thread(target=self.ws.run_forever)
        wst.daemon = True
        wst.start()
