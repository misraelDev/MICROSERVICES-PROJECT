"""
Casos de uso - Orquestación de la lógica de negocio
"""
from typing import List, Optional
from decimal import Decimal
from .domain.entities import Product
from .domain.ports import ProductRepository, MessagePublisher


class CreateProductUseCase:
    """Caso de uso: Crear producto"""

    def __init__(
        self,
        repository: ProductRepository,
        publisher: MessagePublisher
    ):
        self.repository = repository
        self.publisher = publisher

    async def execute(
        self,
        name: str,
        description: str,
        price: Decimal,
        stock: int,
        category: str
    ) -> Product:
        # Crear entidad
        product = Product(
            id=None,
            name=name,
            description=description,
            price=price,
            stock=stock,
            category=category
        )

        # Validar reglas de negocio
        product.validate()

        # Persistir
        created_product = await self.repository.create(product)

        # Publicar evento
        await self.publisher.publish(
            routing_key="product.created",
            message={
                "event": "ProductCreated",
                "product_id": created_product.id,
                "name": created_product.name,
                "price": str(created_product.price),
                "stock": created_product.stock
            }
        )

        return created_product


class GetProductUseCase:
    """Caso de uso: Obtener producto por ID"""

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def execute(self, product_id: int) -> Optional[Product]:
        return await self.repository.get_by_id(product_id)


class ListProductsUseCase:
    """Caso de uso: Listar productos"""

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Product]:
        return await self.repository.get_all(skip, limit)


class UpdateStockUseCase:
    """Caso de uso: Actualizar stock de producto"""

    def __init__(
        self,
        repository: ProductRepository,
        publisher: MessagePublisher
    ):
        self.repository = repository
        self.publisher = publisher

    async def execute(self, product_id: int, quantity: int) -> Product:
        # Obtener producto
        product = await self.repository.get_by_id(product_id)
        if not product:
            raise ValueError(f"Producto {product_id} no encontrado")

        # Aplicar regla de negocio
        if quantity < 0:
            product.reduce_stock(abs(quantity))
            event_type = "StockReduced"
        else:
            product.increase_stock(quantity)
            event_type = "StockIncreased"

        # Persistir cambios
        updated_product = await self.repository.update(product)

        # Publicar evento
        await self.publisher.publish(
            routing_key="product.stock_updated",
            message={
                "event": event_type,
                "product_id": updated_product.id,
                "new_stock": updated_product.stock,
                "change": quantity
            }
        )

        return updated_product


class DeleteProductUseCase:
    """Caso de uso: Eliminar producto"""

    def __init__(
        self,
        repository: ProductRepository,
        publisher: MessagePublisher
    ):
        self.repository = repository
        self.publisher = publisher

    async def execute(self, product_id: int) -> bool:
        deleted = await self.repository.delete(product_id)

        if deleted:
            await self.publisher.publish(
                routing_key="product.deleted",
                message={
                    "event": "ProductDeleted",
                    "product_id": product_id
                }
            )

        return deleted