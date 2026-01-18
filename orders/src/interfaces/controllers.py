"""
Controladores REST - Punto de entrada HTTP
Siguen el estándar REST de Microsoft
"""
from fastapi import APIRouter, HTTPException, status, Request
from typing import List
from .models import (
    OrderCreateRequest,
    OrderResponse,
    OrderUpdateStatusRequest,
    ErrorResponse,
    OrderListResponse
)
from ..application.use_cases import (
    CreateOrderUseCase,
    GetOrderUseCase,
    ListOrdersUseCase,
    UpdateOrderStatusUseCase,
    DeleteOrderUseCase
)
from ..domain.entities import Order


router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])


def create_error_response(
    status_code: int,
    title: str,
    detail: str,
    request: Request
) -> ErrorResponse:
    """Helper para crear respuestas de error estándar"""
    return ErrorResponse(
        type=f"https://api.example.com/errors/{status_code}",
        title=title,
        status=status_code,
        detail=detail,
        instance=str(request.url)
    )


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def create_order(
    order_data: OrderCreateRequest,
    request: Request,
    use_case: CreateOrderUseCase
):
    """
    Crear una nueva orden

    - **customer_id**: ID del cliente
    - **customer_email**: Email del cliente
    - **items**: Lista de items con product_id y quantity
    """
    try:
        # Convertir items a formato esperado por el caso de uso
        items = [
            {"product_id": item.product_id, "quantity": item.quantity}
            for item in order_data.items
        ]

        order = await use_case.execute(
            customer_id=order_data.customer_id,
            customer_email=order_data.customer_email,
            items=items
        )

        return OrderResponse.from_order(order)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "",
    response_model=OrderListResponse,
    responses={500: {"model": ErrorResponse}}
)
async def list_orders(
    request: Request,
    use_case: ListOrdersUseCase,
    skip: int = 0,
    limit: int = 20
):
    """
    Listar órdenes con paginación

    - **skip**: Número de elementos a saltar
    - **limit**: Número máximo de elementos a retornar (max: 100)
    """
    if limit > 100:
        limit = 100

    orders = await use_case.execute(skip=skip, limit=limit)

    items = [OrderResponse.from_order(order) for order in orders]

    return OrderListResponse(
        items=items,
        total=len(items),
        page=skip // limit + 1,
        page_size=limit,
        total_pages=(len(items) + limit - 1) // limit
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_order(
    order_id: int,
    request: Request,
    use_case: GetOrderUseCase
):
    """Obtener una orden por su ID"""
    order = await use_case.execute(order_id)

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Orden {order_id} no encontrada"
        )

    return OrderResponse.from_order(order)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def update_order_status(
    order_id: int,
    status_data: OrderUpdateStatusRequest,
    request: Request,
    use_case: UpdateOrderStatusUseCase
):
    """
    Actualizar estado de una orden

    - **status**: Nuevo estado (pending, confirmed, shipped, delivered, cancelled)
    """
    try:
        order = await use_case.execute(order_id, status_data.status)

        return OrderResponse.from_order(order)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def delete_order(
    order_id: int,
    request: Request,
    use_case: DeleteOrderUseCase
):
    """Eliminar una orden"""
    deleted = await use_case.execute(order_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Orden {order_id} no encontrada"
        )

    return None