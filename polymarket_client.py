import os
import requests
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds

class PolymarketClient:
    def __init__(self):
        self.host = os.getenv("POLYMARKET_HOST", "https://clob.polymarket.com")
        self.key = os.getenv("POLYMARKET_PRIVATE_KEY", None)
        self.chain_id = int(os.getenv("POLYMARKET_CHAIN_ID", "137"))  # Polygon Mainnet

        # Inicialización del cliente CLOB de Polymarket
        if self.key:
            self.client = ClobClient(
                self.host,
                key=self.key,
                chain_id=self.chain_id
            )
            
            # Credenciales API opcionales si usas L2 auth
            api_key = os.getenv("POLYMARKET_API_KEY")
            api_secret = os.getenv("POLYMARKET_API_SECRET")
            api_passphrase = os.getenv("POLYMARKET_API_PASSPHRASE")
            if api_key and api_secret and api_passphrase:
                self.client.set_api_creds(
                    ApiCreds(
                        api_key=api_key,
                        api_secret=api_secret,
                        api_passphrase=api_passphrase,
                    )
                )
        else:
            # Modo lectura sin clave privada
            self.client = ClobClient(self.host)

    def get_active_sports_markets(self):
        """Consulta la Gamma API de Polymarket para obtener mercados de deportes activos"""
        url = "https://gamma-api.polymarket.com/events"
        params = {
            "closed": "false",
            "tag_slug": "sports",
            "limit": 50
        }
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"[Polymarket] Error al consultar eventos: {e}")
            return []

    def get_price(self, token_id: str) -> float:
        """Obtiene el precio actual del token (contrato de SÍ/NO)"""
        try:
            price_data = self.client.get_price(token_id, side="buy")
            return float(price_data.get("price", 0))
        except Exception as e:
            print(f"[Polymarket] Error al obtener precio del token {token_id}: {e}")
            return 0.0

    def place_order(self, token_id: str, price: float, size: float):
        """Coloca una orden de compra en Polymarket en USDC"""
        if not self.key:
            print("[Polymarket] Modo Simulación: Clave privada no configurada. Orden no enviada.")
            return None

        try:
            # Crea y firma la orden usando la wallet
            order = self.client.create_and_post_order(
                token_id=token_id,
                price=price,
                size=size,
                side="BUY"
            )
            return order
        except Exception as e:
            print(f"[Polymarket] Error al colocar orden: {e}")
            return None