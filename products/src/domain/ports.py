"""
Puertos (Interfaces) - Contratos que debe cumplir la infraestructura
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from .entities import Product


class ProductRepository(ABC):
    """Puerto para el repositorio de productos"""

    @abstractmethod
    async def create(self, product: Product) -> Product:
        """Crear un nuevo producto"""
        pass

    @abstractmethod
    async def get_by_id(self, product_id: int) -> Optional[Product]:
        """Obtener producto por ID"""
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """Obtener todos los productos con paginación"""
        pass

    @abstractmethod
    async def update(self, product: Product) -> Product:
        """Actualizar un producto"""
        pass

    @abstractmethod
    async def delete(self, product_id: int) -> bool:
        """Eliminar un producto"""
        pass

    @abstractmethod
    async def find_by_category(self, category: str) -> List[Product]:
        """Buscar productos por categoría"""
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