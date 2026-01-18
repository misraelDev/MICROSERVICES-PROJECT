"""
Punto de entrada de la aplicación
Inyección de dependencias y configuración
"""
import asyncpg
from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
from .infrastructure.repository import PostgresProductRepository
from .infrastructure.rabbitmq import RabbitMQPublisher
from .application.use_cases import (
    CreateProductUseCase,
    GetProductUseCase,
    ListProductsUseCase,
    UpdateStockUseCase,
    DeleteProductUseCase
)
from .interfaces.controllers import router
import os


# Configuración
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5432/products_db"
)
RABBITMQ_URL = os.getenv(
    "RABBITMQ_URL",
    "amqp://guest:guest@localhost:5672/"
)

# Variables globales
db_pool = None
message_publisher = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manejo del ciclo de vida de la aplicación"""
    global db_pool, message_publisher

    # Startup
    db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=5, max_size=20)
    message_publisher = RabbitMQPublisher(RABBITMQ_URL)
    await message_publisher.connect()

    # Crear tabla si no existe
    async with db_pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id SERIAL PRIMARY KEY,
                name VARCHAR(200) NOT NULL,
                description TEXT,
                price DECIMAL(10, 2) NOT NULL,
                stock INTEGER NOT NULL,
                category VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    yield

    # Shutdown
    await message_publisher.close()
    await db_pool.close()


app = FastAPI(
    title="Products Microservice",
    description="Microservicio de gestión de productos",
    version="1.0.0",
    lifespan=lifespan
)


# Dependency injection
def get_repository():
    return PostgresProductRepository(db_pool)


def get_publisher():
    return message_publisher


def get_create_product_use_case(
    repository=Depends(get_repository),
    publisher=Depends(get_publisher)
) -> CreateProductUseCase:
    return CreateProductUseCase(repository, publisher)


def get_get_product_use_case(repository=Depends(get_repository)):
    return GetProductUseCase(repository)


def get_list_products_use_case(repository=Depends(get_repository)):
    return ListProductsUseCase(repository)


def get_update_stock_use_case(
    repository=Depends(get_repository),
    publisher=Depends(get_publisher)
):
    return UpdateStockUseCase(repository, publisher)


def get_delete_product_use_case(
    repository=Depends(get_repository),
    publisher=Depends(get_publisher)
):
    return DeleteProductUseCase(repository, publisher)


# Configurar dependencias en el router
router.dependency_overrides = {
    CreateProductUseCase: get_create_product_use_case,
    GetProductUseCase: get_get_product_use_case,
    ListProductsUseCase: get_list_products_use_case,
    UpdateStockUseCase: get_update_stock_use_case,
    DeleteProductUseCase: get_delete_product_use_case,
}

app.include_router(router)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "products"}