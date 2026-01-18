"""
Adaptador de infraestructura - Implementación del repositorio
Aquí usamos PostgreSQL con asyncpg, pero podría ser cualquier BD
"""
from typing import List, Optional
import asyncpg
from ..domain.entities import Product
from ..domain.ports import ProductRepository
from decimal import Decimal


class PostgresProductRepository(ProductRepository):
    """Implementación del repositorio con PostgreSQL"""

    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool

    async def create(self, product: Product) -> Product:
        query = """
            INSERT INTO products (name, description, price, stock, category)
            VALUES ($1, $2, $3, $4, $5)
            RETURNING id, name, description, price, stock, category
        """

        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                product.name,
                product.description,
                product.price,
                product.stock,
                product.category
            )

            return Product(
                id=row['id'],
                name=row['name'],
                description=row['description'],
                price=Decimal(str(row['price'])),
                stock=row['stock'],
                category=row['category']
            )

    async def get_by_id(self, product_id: int) -> Optional[Product]:
        query = """
            SELECT id, name, description, price, stock, category
            FROM products
            WHERE id = $1
        """

        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, product_id)

            if not row:
                return None

            return Product(
                id=row['id'],
                name=row['name'],
                description=row['description'],
                price=Decimal(str(row['price'])),
                stock=row['stock'],
                category=row['category']
            )

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Product]:
        query = """
            SELECT id, name, description, price, stock, category
            FROM products
            ORDER BY id
            LIMIT $1 OFFSET $2
        """

        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, limit, skip)

            return [
                Product(
                    id=row['id'],
                    name=row['name'],
                    description=row['description'],
                    price=Decimal(str(row['price'])),
                    stock=row['stock'],
                    category=row['category']
                )
                for row in rows
            ]

    async def update(self, product: Product) -> Product:
        query = """
            UPDATE products
            SET name = $1, description = $2, price = $3, stock = $4, category = $5
            WHERE id = $6
            RETURNING id, name, description, price, stock, category
        """

        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                product.name,
                product.description,
                product.price,
                product.stock,
                product.category,
                product.id
            )

            return Product(
                id=row['id'],
                name=row['name'],
                description=row['description'],
                price=Decimal(str(row['price'])),
                stock=row['stock'],
                category=row['category']
            )

    async def delete(self, product_id: int) -> bool:
        query = "DELETE FROM products WHERE id = $1"

        async with self.db_pool.acquire() as conn:
            result = await conn.execute(query, product_id)
            return result == "DELETE 1"

    async def find_by_category(self, category: str) -> List[Product]:
        query = """
            SELECT id, name, description, price, stock, category
            FROM products
            WHERE category = $1
        """

        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, category)

            return [
                Product(
                    id=row['id'],
                    name=row['name'],
                    description=row['description'],
                    price=Decimal(str(row['price'])),
                    stock=row['stock'],
                    category=row['category']
                )
                for row in rows
            ]