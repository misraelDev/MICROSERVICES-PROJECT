"""
Entidades del dominio - Lógica de negocio pura
No dependen de frameworks ni infraestructura
"""
from dataclasses import dataclass
from typing import Optional
from decimal import Decimal


@dataclass
class Product:
    """Entidad Product - Representa un producto en el dominio"""
    id: Optional[int]
    name: str
    description: str
    price: Decimal
    stock: int
    category: str

    def reduce_stock(self, quantity: int) -> None:
        """Regla de negocio: Reducir stock"""
        if quantity <= 0:
            raise ValueError("La cantidad debe ser mayor a 0")

        if self.stock < quantity:
            raise ValueError(
                f"Stock insuficiente. Disponible: {self.stock}, "
                f"Solicitado: {quantity}"
            )

        self.stock -= quantity

    def increase_stock(self, quantity: int) -> None:
        """Regla de negocio: Aumentar stock"""
        if quantity <= 0:
            raise ValueError("La cantidad debe ser mayor a 0")

        self.stock += quantity

    def is_available(self) -> bool:
        """Regla de negocio: Verificar disponibilidad"""
        return self.stock > 0

    def validate(self) -> None:
        """Validaciones del dominio"""
        if not self.name or len(self.name.strip()) == 0:
            raise ValueError("El nombre del producto es requerido")

        if self.price <= 0:
            raise ValueError("El precio debe ser mayor a 0")

        if self.stock < 0:
            raise ValueError("El stock no puede ser negativo")

        if not self.category or len(self.category.strip()) == 0:
            raise ValueError("La categoría es requerida")