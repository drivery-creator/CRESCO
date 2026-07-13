import requests

class TelegramNotifier:
    def init(self):
        self.token = "8909997987:AAH12-e-u5_Bb1FrMuWFSdSGWtI2r04h8hY"
        # Lista de difusión corregida en plural: [Hijo, Jarnor]
        self.chat_ids = ["7180621201", "8886849919"]
        self.base_url = f"https://api.telegram.org/bot{self.token}/sendMessage"

    def enviar_alerta(self, mensaje):
        for chat_id in self.chat_ids:
            payload = {
                "chat_id": chat_id,
                "text": mensaje,
                "parse_mode": "Markdown"
            }
            try:
                requests.post(self.base_url, json=payload, timeout=5)
            except Exception:
                continue # Si un teléfono falla, el otro sigue intentando
