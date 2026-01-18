"""
Puertos (Interfaces) - Contratos que debe cumplir la infraestructura
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from .entities import Order, OrderItem, OrderStatus


class OrderRepository(ABC):
    """Puerto para el repositorio de órdenes"""

    @abstractmethod
    async def create(self, order: Order) -> Order:
        """Crear una nueva orden"""
        pass

    @abstractmethod
    async def get_by_id(self, order_id: int) -> Optional[Order]:
        """Obtener orden por ID"""
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        """Obtener todas las órdenes con paginación"""
        pass

    @abstractmethod
    async def update(self, order: Order) -> Order:
        """Actualizar una orden"""
        pass

    @abstractmethod
    async def delete(self, order_id: int) -> bool:
        """Eliminar una orden"""
        pass

    @abstractmethod
    async def get_by_customer(self, customer_id: str) -> List[Order]:
        """Buscar órdenes por cliente"""
        pass


class ProductsServiceClient(ABC):
    """Puerto para cliente del servicio de productos"""

    @abstractmethod
    async def get_product(self, product_id: int) -> Optional[dict]:
        """Obtener información de un producto"""
        pass

    @abstractmethod
    async def check_stock(self, product_id: int, quantity: int) -> bool:
        """Verificar si hay stock suficiente"""
        pass

    @abstractmethod
    async def reduce_stock(self, product_id: int, quantity: int) -> bool:
        """Reducir stock de un producto"""
        pass


class MessagePublisher(ABC):
    """Puerto para publicar eventos/mensajes"""

    @abstractmethod
    async def publish(self, routing_key: str, message: dict) -> None:
        """Publicar un mensaje al broker"""
        pass

    @abstractmethod
    async def close(self) -> None:
        """Cerrar conexión"""
        pass