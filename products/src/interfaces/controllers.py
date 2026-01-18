"""
Controladores REST - Punto de entrada HTTP
Siguen el estándar REST de Microsoft
"""
from fastapi import APIRouter, HTTPException, status, Request
from typing import List
from .models import (
    ProductCreateRequest,
    ProductResponse,
    StockUpdateRequest,
    ErrorResponse,
    ProductListResponse
)
from ..application.use_cases import (
    CreateProductUseCase,
    GetProductUseCase,
    ListProductsUseCase,
    UpdateStockUseCase,
    DeleteProductUseCase
)
from ..domain.entities import Product


router = APIRouter(prefix="/api/v1/products", tags=["Products"])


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
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def create_product(
    product_data: ProductCreateRequest,
    request: Request,
    use_case: CreateProductUseCase
):
    """
    Crear un nuevo producto

    - **name**: Nombre del producto
    - **description**: Descripción detallada
    - **price**: Precio en formato decimal
    - **stock**: Cantidad disponible
    - **category**: Categoría del producto
    """
    try:
        product = await use_case.execute(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            stock=product_data.stock,
            category=product_data.category
        )

        return ProductResponse.from_product(product)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "",
    response_model=ProductListResponse,
    responses={500: {"model": ErrorResponse}}
)
async def list_products(
    request: Request,
    use_case: ListProductsUseCase,
    skip: int = 0,
    limit: int = 20
):
    """
    Listar productos con paginación

    - **skip**: Número de elementos a saltar
    - **limit**: Número máximo de elementos a retornar (max: 100)
    """
    if limit > 100:
        limit = 100

    products = await use_case.execute(skip=skip, limit=limit)

    items = [
        ProductResponse.from_product(p)
        for p in products
    ]

    return ProductListResponse(
        items=items,
        total=len(items),
        page=skip // limit + 1,
        page_size=limit,
        total_pages=(len(items) + limit - 1) // limit
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_product(
    product_id: int,
    request: Request,
    use_case: GetProductUseCase
):
    """Obtener un producto por su ID"""
    product = await use_case.execute(product_id)

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto {product_id} no encontrado"
        )

    return ProductResponse.from_product(product)


@router.patch(
    "/{product_id}/stock",
    response_model=ProductResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def update_stock(
    product_id: int,
    stock_data: StockUpdateRequest,
    request: Request,
    use_case: UpdateStockUseCase
):
    """
    Actualizar stock de un producto

    - **quantity**: Cantidad a sumar (positivo) o restar (negativo)
    """
    try:
        product = await use_case.execute(product_id, stock_data.quantity)

        return ProductResponse.from_product(product)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def delete_product(
    product_id: int,
    request: Request,
    use_case: DeleteProductUseCase
):
    """Eliminar un producto"""
    deleted = await use_case.execute(product_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto {product_id} no encontrado"
        )

    return None