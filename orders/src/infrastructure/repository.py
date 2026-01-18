"""
Adaptador de infraestructura - Implementación del repositorio
Aquí usamos PostgreSQL con asyncpg, pero podría ser cualquier BD
"""
from typing import List, Optional
import asyncpg
import json
from ..domain.entities import Order, OrderItem, OrderStatus
from ..domain.ports import OrderRepository
from decimal import Decimal


class PostgresOrderRepository(OrderRepository):
    """Implementación del repositorio con PostgreSQL"""

    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool

    async def create(self, order: Order) -> Order:
        # Convertir items a JSON para almacenamiento
        items_json = json.dumps([
            {
                "product_id": item.product_id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price),
                "total_price": str(item.total_price)
            }
            for item in order.items
        ])

        query = """
            INSERT INTO orders (customer_id, customer_email, items, status, total_amount)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id, customer_id, customer_email, items, status, total_amount
        """

        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                order.customer_id,
                order.customer_email,
                items_json,
                order.status.value,
                order.total_amount
            )

            # Reconstruir items desde JSON
            items_data = json.loads(row['items'])
            items = [
                OrderItem(
                    product_id=item['product_id'],
                    product_name=item['product_name'],
                    quantity=item['quantity'],
                    unit_price=Decimal(item['unit_price']),
                    total_price=Decimal(item['total_price'])
                )
                for item in items_data
            ]

            return Order(
                id=row['id'],
                customer_id=row['customer_id'],
                customer_email=row['customer_email'],
                items=items,
                status=OrderStatus(row['status']),
                total_amount=Decimal(str(row['total_amount']))
            )

    async def get_by_id(self, order_id: int) -> Optional[Order]:
        query = """
            SELECT id, customer_id, customer_email, items, status, total_amount
            FROM orders
            WHERE id = $1
        """

        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, order_id)

            if not row:
                return None

            # Reconstruir items desde JSON
            items_data = json.loads(row['items'])
            items = [
                OrderItem(
                    product_id=item['product_id'],
                    product_name=item['product_name'],
                    quantity=item['quantity'],
                    unit_price=Decimal(item['unit_price']),
                    total_price=Decimal(item['total_price'])
                )
                for item in items_data
            ]

            return Order(
                id=row['id'],
                customer_id=row['customer_id'],
                customer_email=row['customer_email'],
                items=items,
                status=OrderStatus(row['status']),
                total_amount=Decimal(str(row['total_amount']))
            )

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        query = """
            SELECT id, customer_id, customer_email, items, status, total_amount
            FROM orders
            ORDER BY id DESC
            LIMIT $1 OFFSET $2
        """

        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, limit, skip)

            orders = []
            for row in rows:
                # Reconstruir items desde JSON
                items_data = json.loads(row['items'])
                items = [
                    OrderItem(
                        product_id=item['product_id'],
                        product_name=item['product_name'],
                        quantity=item['quantity'],
                        unit_price=Decimal(item['unit_price']),
                        total_price=Decimal(item['total_price'])
                    )
                    for item in items_data
                ]

                orders.append(Order(
                    id=row['id'],
                    customer_id=row['customer_id'],
                    customer_email=row['customer_email'],
                    items=items,
                    status=OrderStatus(row['status']),
                    total_amount=Decimal(str(row['total_amount']))
                ))

            return orders

    async def update(self, order: Order) -> Order:
        # Convertir items a JSON
        items_json = json.dumps([
            {
                "product_id": item.product_id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit_price": str(item.unit_price),
                "total_price": str(item.total_price)
            }
            for item in order.items
        ])

        query = """
            UPDATE orders
            SET customer_id = $1, customer_email = $2, items = $3,
                status = $4, total_amount = $5
            WHERE id = $6
            RETURNING id, customer_id, customer_email, items, status, total_amount
        """

        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                order.customer_id,
                order.customer_email,
                items_json,
                order.status.value,
                order.total_amount,
                order.id
            )

            # Reconstruir items desde JSON
            items_data = json.loads(row['items'])
            items = [
                OrderItem(
                    product_id=item['product_id'],
                    product_name=item['product_name'],
                    quantity=item['quantity'],
                    unit_price=Decimal(item['unit_price']),
                    total_price=Decimal(item['total_price'])
                )
                for item in items_data
            ]

            return Order(
                id=row['id'],
                customer_id=row['customer_id'],
                customer_email=row['customer_email'],
                items=items,
                status=OrderStatus(row['status']),
                total_amount=Decimal(str(row['total_amount']))
            )

    async def delete(self, order_id: int) -> bool:
        query = "DELETE FROM orders WHERE id = $1"

        async with self.db_pool.acquire() as conn:
            result = await conn.execute(query, order_id)
            return result == "DELETE 1"

    async def get_by_customer(self, customer_id: str) -> List[Order]:
        query = """
            SELECT id, customer_id, customer_email, items, status, total_amount
            FROM orders
            WHERE customer_id = $1
            ORDER BY id DESC
        """

        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, customer_id)

            orders = []
            for row in rows:
                # Reconstruir items desde JSON
                items_data = json.loads(row['items'])
                items = [
                    OrderItem(
                        product_id=item['product_id'],
                        product_name=item['product_name'],
                        quantity=item['quantity'],
                        unit_price=Decimal(item['unit_price']),
                        total_price=Decimal(item['total_price'])
                    )
                    for item in items_data
                ]

                orders.append(Order(
                    id=row['id'],
                    customer_id=row['customer_id'],
                    customer_email=row['customer_email'],
                    items=items,
                    status=OrderStatus(row['status']),
                    total_amount=Decimal(str(row['total_amount']))
                ))

            return orders