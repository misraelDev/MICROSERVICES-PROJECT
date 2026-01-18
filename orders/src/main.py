"""
Punto de entrada de la aplicación
Inyección de dependencias y configuración
"""
import asyncpg
from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
from .infrastructure.repository import PostgresOrderRepository
from .infrastructure.products_client import HTTPProductsServiceClient
from .infrastructure.rabbitmq import RabbitMQPublisher
from .application.use_cases import (
    CreateOrderUseCase,
    GetOrderUseCase,
    ListOrdersUseCase,
    UpdateOrderStatusUseCase,
    DeleteOrderUseCase
)
from .interfaces.controllers import router
import os


# Configuración
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://user:password@localhost:5432/orders_db"
)
RABBITMQ_URL = os.getenv(
    "RABBITMQ_URL",
    "amqp://guest:guest@localhost:5672/"
)
PRODUCTS_SERVICE_URL = os.getenv(
    "PRODUCTS_SERVICE_URL",
    "http://localhost:8000"
)

# Variables globales
db_pool = None
products_client = None
message_publisher = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manejo del ciclo de vida de la aplicación"""
    global db_pool, products_client, message_publisher

    # Startup
    db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=5, max_size=20)
    products_client = HTTPProductsServiceClient(PRODUCTS_SERVICE_URL)
    message_publisher = RabbitMQPublisher(RABBITMQ_URL)
    await message_publisher.connect()

    # Crear tabla si no existe
    async with db_pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                customer_id VARCHAR(100) NOT NULL,
                customer_email VARCHAR(200) NOT NULL,
                items JSONB NOT NULL,
                status VARCHAR(20) NOT NULL,
                total_amount DECIMAL(10, 2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    yield

    # Shutdown
    await message_publisher.close()
    if products_client:
        await products_client.close()
    await db_pool.close()


app = FastAPI(
    title="Orders Microservice",
    description="Microservicio de gestión de órdenes",
    version="1.0.0",
    lifespan=lifespan
)


# Dependency injection
def get_repository():
    return PostgresOrderRepository(db_pool)


def get_products_client():
    return products_client


def get_publisher():
    return message_publisher


def get_create_order_use_case(
    repository=Depends(get_repository),
    products_client=Depends(get_products_client),
    publisher=Depends(get_publisher)
) -> CreateOrderUseCase:
    return CreateOrderUseCase(repository, products_client, publisher)


def get_get_order_use_case(repository=Depends(get_repository)):
    return GetOrderUseCase(repository)


def get_list_orders_use_case(repository=Depends(get_repository)):
    return ListOrdersUseCase(repository)


def get_update_order_status_use_case(
    repository=Depends(get_repository),
    publisher=Depends(get_publisher)
):
    return UpdateOrderStatusUseCase(repository, publisher)


def get_delete_order_use_case(
    repository=Depends(get_repository),
    publisher=Depends(get_publisher)
):
    return DeleteOrderUseCase(repository, publisher)


# Configurar dependencias en el router
router.dependency_overrides = {
    CreateOrderUseCase: get_create_order_use_case,
    GetOrderUseCase: get_get_order_use_case,
    ListOrdersUseCase: get_list_orders_use_case,
    UpdateOrderStatusUseCase: get_update_order_status_use_case,
    DeleteOrderUseCase: get_delete_order_use_case,
}

app.include_router(router)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "orders"}