"""
Tests unitarios para entidades del dominio
"""
import pytest
from src.domain.entities import Product


def test_product_creation():
    """Test creación de producto válida"""
    product = Product(
        id=1,
        name="Test Product",
        description="Test Description",
        price=100.50,
        stock=10,
        category="test"
    )

    assert product.id == 1
    assert product.name == "Test Product"
    assert product.price == 100.50
    assert product.stock == 10
    assert product.is_available() is True


def test_product_reduce_stock():
    """Test reducción de stock válida"""
    product = Product(
        id=1,
        name="Test Product",
        description="Test Description",
        price=100.50,
        stock=10,
        category="test"
    )

    product.reduce_stock(5)

    assert product.stock == 5


def test_product_reduce_stock_insufficient():
    """Test reducción de stock insuficiente"""
    product = Product(
        id=1,
        name="Test Product",
        description="Test Description",
        price=100.50,
        stock=5,
        category="test"
    )

    with pytest.raises(ValueError, match="Stock insuficiente"):
        product.reduce_stock(10)


def test_product_increase_stock():
    """Test aumento de stock válido"""
    product = Product(
        id=1,
        name="Test Product",
        description="Test Description",
        price=100.50,
        stock=5,
        category="test"
    )

    product.increase_stock(3)

    assert product.stock == 8


def test_product_validate_valid():
    """Test validación de producto válido"""
    product = Product(
        id=1,
        name="Valid Product",
        description="Valid Description",
        price=50.00,
        stock=5,
        category="electronics"
    )

    # No debería lanzar excepción
    product.validate()


def test_product_validate_invalid_name():
    """Test validación de producto con nombre inválido"""
    product = Product(
        id=1,
        name="",  # Nombre vacío
        description="Valid Description",
        price=50.00,
        stock=5,
        category="electronics"
    )

    with pytest.raises(ValueError, match="El nombre del producto es requerido"):
        product.validate()


def test_product_validate_negative_price():
    """Test validación de producto con precio negativo"""
    product = Product(
        id=1,
        name="Valid Product",
        description="Valid Description",
        price=-10.00,
        stock=5,
        category="electronics"
    )

    with pytest.raises(ValueError, match="El precio debe ser mayor a 0"):
        product.validate()


def test_product_validate_negative_stock():
    """Test validación de producto con stock negativo"""
    product = Product(
        id=1,
        name="Valid Product",
        description="Valid Description",
        price=50.00,
        stock=-1,
        category="electronics"
    )

    with pytest.raises(ValueError, match="El stock no puede ser negativo"):
        product.validate()


def test_product_is_available():
    """Test verificación de disponibilidad"""
    available_product = Product(
        id=1,
        name="Available",
        description="Test",
        price=10.00,
        stock=1,
        category="test"
    )

    unavailable_product = Product(
        id=2,
        name="Unavailable",
        description="Test",
        price=10.00,
        stock=0,
        category="test"
    )

    assert available_product.is_available() is True
    assert unavailable_product.is_available() is False