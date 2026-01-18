"""
Tests unitarios para entidades del dominio
"""
import pytest
from src.domain.entities import Order, OrderItem, OrderStatus
from decimal import Decimal


def test_order_item_creation():
    """Test creación de item de orden válida"""
    item = OrderItem(
        product_id=1,
        product_name="Test Product",
        quantity=2,
        unit_price=Decimal('10.50'),
        total_price=Decimal('21.00')
    )

    assert item.product_id == 1
    assert item.quantity == 2
    assert item.unit_price == Decimal('10.50')
    assert item.calculate_total() == Decimal('21.00')


def test_order_creation():
    """Test creación de orden válida"""
    items = [
        OrderItem(1, "Product A", 2, Decimal('10.00'), Decimal('20.00')),
        OrderItem(2, "Product B", 1, Decimal('15.00'), Decimal('15.00'))
    ]

    order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=items,
        status=OrderStatus.PENDING,
        total_amount=Decimal('35.00')
    )

    assert order.id == 1
    assert order.customer_id == "customer123"
    assert order.status == OrderStatus.PENDING
    assert order.calculate_total() == Decimal('35.00')


def test_order_can_be_cancelled():
    """Test reglas de negocio para cancelación"""
    pending_order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.PENDING,
        total_amount=Decimal('0')
    )

    confirmed_order = Order(
        id=2,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.CONFIRMED,
        total_amount=Decimal('0')
    )

    shipped_order = Order(
        id=3,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.SHIPPED,
        total_amount=Decimal('0')
    )

    assert pending_order.can_be_cancelled() is True
    assert confirmed_order.can_be_cancelled() is True
    assert shipped_order.can_be_cancelled() is False


def test_order_can_be_shipped():
    """Test reglas de negocio para envío"""
    confirmed_order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.CONFIRMED,
        total_amount=Decimal('0')
    )

    pending_order = Order(
        id=2,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.PENDING,
        total_amount=Decimal('0')
    )

    assert confirmed_order.can_be_shipped() is True
    assert pending_order.can_be_shipped() is False


def test_order_cancel():
    """Test cancelación de orden"""
    order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.PENDING,
        total_amount=Decimal('0')
    )

    order.cancel()

    assert order.status == OrderStatus.CANCELLED


def test_order_cancel_invalid():
    """Test cancelación inválida"""
    order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.SHIPPED,
        total_amount=Decimal('0')
    )

    with pytest.raises(ValueError, match="No se puede cancelar"):
        order.cancel()


def test_order_ship():
    """Test envío de orden"""
    order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.CONFIRMED,
        total_amount=Decimal('0')
    )

    order.ship()

    assert order.status == OrderStatus.SHIPPED


def test_order_deliver():
    """Test entrega de orden"""
    order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=[],
        status=OrderStatus.SHIPPED,
        total_amount=Decimal('0')
    )

    order.deliver()

    assert order.status == OrderStatus.DELIVERED


def test_order_validate_valid():
    """Test validación de orden válida"""
    items = [
        OrderItem(1, "Product A", 1, Decimal('10.00'), Decimal('10.00'))
    ]

    order = Order(
        id=1,
        customer_id="customer123",
        customer_email="test@example.com",
        items=items,
        status=OrderStatus.PENDING,
        total_amount=Decimal('10.00')
    )

    # No debería lanzar excepción
    order.validate()


def test_order_validate_invalid_customer():
    """Test validación de orden con cliente inválido"""
    order = Order(
        id=1,
        customer_id="",  # Cliente vacío
        customer_email="test@example.com",
        items=[OrderItem(1, "Product A", 1, Decimal('10.00'), Decimal('10.00'))],
        status=OrderStatus.PENDING,
        total_amount=Decimal('10.00')
    )

    with pytest.raises(ValueError, match="El ID del cliente es requerido"):
        order.validate()