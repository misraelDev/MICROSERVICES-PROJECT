"""
Adaptador de infraestructura - Implementación del publisher de mensajes
Aquí usamos RabbitMQ con aio-pika, pero podría ser cualquier broker
"""
import aio_pika
from ..domain.ports import MessagePublisher


class RabbitMQPublisher(MessagePublisher):
    """Implementación del publisher con RabbitMQ"""

    def __init__(self, connection_url: str):
        self.connection_url = connection_url
        self.connection = None
        self.channel = None

    async def connect(self) -> None:
        """Establecer conexión con RabbitMQ"""
        self.connection = await aio_pika.connect_robust(self.connection_url)
        self.channel = await self.connection.channel()

    async def publish(self, routing_key: str, message: dict) -> None:
        """Publicar un mensaje al broker"""
        if not self.channel:
            raise RuntimeError("No hay conexión establecida con RabbitMQ")

        await self.channel.default_exchange.publish(
            aio_pika.Message(body=str(message).encode()),
            routing_key=routing_key
        )

    async def close(self) -> None:
        """Cerrar conexión"""
        if self.connection:
            await self.connection.close()