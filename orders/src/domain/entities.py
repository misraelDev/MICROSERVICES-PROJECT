"""
Entidades del dominio - Lógica de negocio pura
No dependen de frameworks ni infraestructura
"""
from dataclasses import dataclass
from typing import List, Optional
from decimal import Decimal
from enum import Enum


class OrderStatus(Enum):
    """Estados posibles de una orden"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass
class OrderItem:
    """Item de una orden"""
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal

    def calculate_total(self) -> Decimal:
        """Calcular total del item"""
        return self.unit_price * self.quantity


@dataclass
class Order:
    """Entidad Order - Representa una orden en el dominio"""
    id: Optional[int]
    customer_id: str
    customer_email: str
    items: List[OrderItem]
    status: OrderStatus
    total_amount: Decimal

    def calculate_total(self) -> Decimal:
        """Calcular total de la orden"""
        total = sum((item.calculate_total() for item in self.items), Decimal('0'))
        return total

    def can_be_cancelled(self) -> bool:
        """Regla de negocio: verificar si la orden puede ser cancelada"""
        return self.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED]

    def can_be_shipped(self) -> bool:
        """Regla de negocio: verificar si la orden puede ser enviada"""
        return self.status == OrderStatus.CONFIRMED

    def cancel(self) -> None:
        """Regla de negocio: cancelar orden"""
        if not self.can_be_cancelled():
            raise ValueError(f"No se puede cancelar una orden en estado {self.status.value}")

        self.status = OrderStatus.CANCELLED

    def ship(self) -> None:
        """Regla de negocio: marcar como enviada"""
        if not self.can_be_shipped():
            raise ValueError(f"No se puede enviar una orden en estado {self.status.value}")

        self.status = OrderStatus.SHIPPED

    def deliver(self) -> None:
        """Regla de negocio: marcar como entregada"""
        if self.status != OrderStatus.SHIPPED:
            raise ValueError(f"No se puede entregar una orden en estado {self.status.value}")

        self.status = OrderStatus.DELIVERED

    def validate(self) -> None:
        """Validaciones del dominio"""
        if not self.customer_id or len(self.customer_id.strip()) == 0:
            raise ValueError("El ID del cliente es requerido")

        if not self.customer_email or len(self.customer_email.strip()) == 0:
            raise ValueError("El email del cliente es requerido")

        if not self.items or len(self.items) == 0:
            raise ValueError("La orden debe tener al menos un item")

        for item in self.items:
            if item.quantity <= 0:
                raise ValueError("La cantidad de cada item debe ser mayor a 0")
            if item.unit_price <= 0:
                raise ValueError("El precio unitario debe ser mayor a 0")