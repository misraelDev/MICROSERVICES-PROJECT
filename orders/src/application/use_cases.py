"""
Casos de uso - Orquestación de la lógica de negocio
"""
from typing import List, Optional
from decimal import Decimal
from .domain.entities import Order, OrderItem, OrderStatus
from .domain.ports import OrderRepository, ProductsServiceClient, MessagePublisher


class CreateOrderUseCase:
    """Caso de uso: Crear orden"""

    def __init__(
        self,
        repository: OrderRepository,
        products_client: ProductsServiceClient,
        publisher: MessagePublisher
    ):
        self.repository = repository
        self.products_client = products_client
        self.publisher = publisher

    async def execute(
        self,
        customer_id: str,
        customer_email: str,
        items: List[dict]
    ) -> Order:
        # Verificar stock y obtener información de productos
        order_items = []
        for item_data in items:
            product_id = item_data["product_id"]
            quantity = item_data["quantity"]

            # Obtener producto
            product = await self.products_client.get_product(product_id)
            if not product:
                raise ValueError(f"Producto {product_id} no encontrado")

            # Verificar stock
            if not await self.products_client.check_stock(product_id, quantity):
                raise ValueError(f"Stock insuficiente para producto {product_id}")

            # Crear item de orden
            order_item = OrderItem(
                product_id=product_id,
                product_name=product["name"],
                quantity=quantity,
                unit_price=Decimal(str(product["price"])),
                total_price=Decimal(str(product["price"])) * quantity
            )
            order_items.append(order_item)

        # Crear entidad orden
        order = Order(
            id=None,
            customer_id=customer_id,
            customer_email=customer_email,
            items=order_items,
            status=OrderStatus.PENDING,
            total_amount=sum((item.total_price for item in order_items), Decimal('0'))
        )

        # Validar reglas de negocio
        order.validate()

        # Persistir orden
        created_order = await self.repository.create(order)

        # Reducir stock de productos
        for item in order_items:
            await self.products_client.reduce_stock(item.product_id, item.quantity)

        # Publicar evento
        await self.publisher.publish(
            routing_key="order.created",
            message={
                "event": "OrderCreated",
                "order_id": created_order.id,
                "customer_id": created_order.customer_id,
                "total_amount": str(created_order.total_amount),
                "items_count": len(created_order.items)
            }
        )

        return created_order


class GetOrderUseCase:
    """Caso de uso: Obtener orden por ID"""

    def __init__(self, repository: OrderRepository):
        self.repository = repository

    async def execute(self, order_id: int) -> Optional[Order]:
        return await self.repository.get_by_id(order_id)


class ListOrdersUseCase:
    """Caso de uso: Listar órdenes"""

    def __init__(self, repository: OrderRepository):
        self.repository = repository

    async def execute(self, skip: int = 0, limit: int = 100) -> List[Order]:
        return await self.repository.get_all(skip, limit)


class UpdateOrderStatusUseCase:
    """Caso de uso: Actualizar estado de orden"""

    def __init__(
        self,
        repository: OrderRepository,
        publisher: MessagePublisher
    ):
        self.repository = repository
        self.publisher = publisher

    async def execute(self, order_id: int, new_status: OrderStatus) -> Order:
        # Obtener orden
        order = await self.repository.get_by_id(order_id)
        if not order:
            raise ValueError(f"Orden {order_id} no encontrada")

        # Aplicar regla de negocio según nuevo estado
        if new_status == OrderStatus.CONFIRMED:
            order.status = OrderStatus.CONFIRMED
            event_type = "OrderConfirmed"
        elif new_status == OrderStatus.SHIPPED:
            order.ship()
            event_type = "OrderShipped"
        elif new_status == OrderStatus.DELIVERED:
            order.deliver()
            event_type = "OrderDelivered"
        elif new_status == OrderStatus.CANCELLED:
            order.cancel()
            event_type = "OrderCancelled"
        else:
            raise ValueError(f"Estado no válido: {new_status.value}")

        # Persistir cambios
        updated_order = await self.repository.update(order)

        # Publicar evento
        await self.publisher.publish(
            routing_key="order.status_updated",
            message={
                "event": event_type,
                "order_id": updated_order.id,
                "new_status": updated_order.status.value
            }
        )

        return updated_order


class DeleteOrderUseCase:
    """Caso de uso: Eliminar orden"""

    def __init__(
        self,
        repository: OrderRepository,
        publisher: MessagePublisher
    ):
        self.repository = repository
        self.publisher = publisher

    async def execute(self, order_id: int) -> bool:
        deleted = await self.repository.delete(order_id)

        if deleted:
            await self.publisher.publish(
                routing_key="order.deleted",
                message={
                    "event": "OrderDeleted",
                    "order_id": order_id
                }
            )

        return deleted