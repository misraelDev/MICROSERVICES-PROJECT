"""
DTOs (Data Transfer Objects) para la API REST
Siguen el estándar de Microsoft API Design
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from decimal import Decimal
from datetime import datetime
from ..domain.entities import OrderStatus


class OrderItemRequest(BaseModel):
    """Request para item de orden"""
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class OrderCreateRequest(BaseModel):
    """Request para crear orden"""
    customer_id: str = Field(..., min_length=1, max_length=100)
    customer_email: str = Field(..., min_length=1, max_length=200)
    items: List[OrderItemRequest] = Field(..., min_length=1)


class OrderUpdateStatusRequest(BaseModel):
    """Request para actualizar estado de orden"""
    status: OrderStatus


class OrderItemResponse(BaseModel):
    """Response para item de orden"""
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    total_price: Decimal

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    """Response de orden"""
    id: int
    customer_id: str
    customer_email: str
    items: List[OrderItemResponse]
    status: OrderStatus
    total_amount: Decimal
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_order(cls, order) -> "OrderResponse":
        return cls(
            id=order.id,
            customer_id=order.customer_id,
            customer_email=order.customer_email,
            items=[
                OrderItemResponse(
                    product_id=item.product_id,
                    product_name=item.product_name,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    total_price=item.total_price
                )
                for item in order.items
            ],
            status=order.status,
            total_amount=order.total_amount
        )


class OrderListResponse(BaseModel):
    """Response para lista de órdenes con paginación"""
    items: List[OrderResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ErrorResponse(BaseModel):
    """Response estándar de error - RFC 7807"""
    type: str = Field(
        default="about:blank",
        description="URI de referencia que identifica el tipo de problema"
    )
    title: str = Field(
        ...,
        description="Resumen corto y legible del problema"
    )
    status: int = Field(
        ...,
        description="Código de estado HTTP"
    )
    detail: str = Field(
        ...,
        description="Explicación específica de esta ocurrencia del problema"
    )
    instance: str = Field(
        ...,
        description="URI que identifica la ocurrencia específica del problema"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp del error"
    )