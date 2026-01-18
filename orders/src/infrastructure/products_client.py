"""
Adaptador de infraestructura - Cliente HTTP para servicio de productos
"""
import httpx
from typing import Optional
from ..domain.ports import ProductsServiceClient


class HTTPProductsServiceClient(ProductsServiceClient):
    """Implementación del cliente usando HTTP"""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.AsyncClient()

    async def get_product(self, product_id: int) -> Optional[dict]:
        """Obtener información de un producto"""
        try:
            response = await self.client.get(f"{self.base_url}/api/v1/products/{product_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except httpx.RequestError:
            return None

    async def check_stock(self, product_id: int, quantity: int) -> bool:
        """Verificar si hay stock suficiente"""
        try:
            product = await self.get_product(product_id)
            if product and product.get('stock', 0) >= quantity:
                return True
            return False
        except Exception:
            return False

    async def reduce_stock(self, product_id: int, quantity: int) -> bool:
        """Reducir stock de un producto"""
        try:
            response = await self.client.patch(
                f"{self.base_url}/api/v1/products/{product_id}/stock",
                json={"quantity": -quantity}
            )
            return response.status_code == 200
        except httpx.RequestError:
            return False

    async def close(self) -> None:
        """Cerrar cliente HTTP"""
        await self.client.aclose()