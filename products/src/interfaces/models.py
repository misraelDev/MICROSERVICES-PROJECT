"""
DTOs (Data Transfer Objects) para la API REST
Siguen el estándar de Microsoft API Design
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal
from datetime import datetime


class ProductCreateRequest(BaseModel):
    """Request para crear producto"""
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., max_length=1000)
    price: Decimal = Field(..., gt=0, decimal_places=2)
    stock: int = Field(..., ge=0)
    category: str = Field(..., min_length=1, max_length=100)


class ProductUpdateRequest(BaseModel):
    """Request para actualizar producto"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    stock: Optional[int] = Field(None, ge=0)
    category: Optional[str] = Field(None, min_length=1, max_length=100)


class StockUpdateRequest(BaseModel):
    """Request para actualizar stock"""
    quantity: int = Field(..., description="Cantidad a sumar (positivo) o restar (negativo)")


class ProductResponse(BaseModel):
    """Response de producto - Sigue HATEOAS parcialmente"""
    id: int
    name: str
    description: str
    price: Decimal
    stock: int
    category: str
    available: bool

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_product(cls, product) -> "ProductResponse":
        return cls(
            id=product.id,
            name=product.name,
            description=product.description,
            price=product.price,
            stock=product.stock,
            category=product.category,
            available=product.is_available()
        )


class ProductListResponse(BaseModel):
    """Response para lista de productos con paginación"""
    items: list[ProductResponse]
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