"""
Endpoints REST para gestión de productos
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.schemas.producto import ProductoCreate, ProductoUpdate, ProductoResponse
from app.crud.producto import producto_crud

# Router para productos
router = APIRouter(
    prefix="/apiv1/productos",
    tags=["productos"],
    responses={404: {"description": "Producto no encontrado"}}
)


@router.post(
    "/", 
    response_model=ProductoResponse, 
    status_code=status.HTTP_201_CREATED,
    summary="Crear producto",
    description="""
    Crear un nuevo producto en el catálogo de la panadería.
    
    ## Casos de Prueba:
    
    ### ✅ Caso Exitoso:
    - **Pan Francés**: SKU único, precio válido, stock positivo
    - **Croissant**: Categoría Pastelería, precio con decimales
    - **Café**: Categoría Bebidas, stock alto
    
    ### ❌ Casos de Error:
    - **SKU Duplicado**: Usar un SKU que ya existe (ej: PAN-0001)
    - **Precio Inválido**: Precio negativo o cero
    - **Categoría Inválida**: Usar categoría no permitida
    - **Stock Negativo**: Stock menor a 0
    
    ### 🧪 Ejemplos de Test:
    1. Crear producto válido → Respuesta 201
    2. Crear con SKU duplicado → Error 400
    3. Crear con precio negativo → Error 422
    4. Crear con categoría inválida → Error 422
    """
)
def crear_producto(
    producto: ProductoCreate,
    db: Session = Depends(get_db)
):
    """
    Crear un nuevo producto:
    
    - **nombre**: Nombre del producto (obligatorio, máximo 150 caracteres)
    - **sku**: SKU único del producto (obligatorio)
    - **categoria**: Categoría válida (Pan, Pastelería, Bebidas, Otros)
    - **precio_unitario**: Precio mayor a 0 con 2 decimales
    - **stock**: Cantidad en stock (≥0)
    - **disponible**: Indica si está disponible (por defecto true)
    """
    try:
        # Verificar si ya existe un producto con ese SKU
        existing_producto = producto_crud.get_by_sku(db, producto.sku)
        if existing_producto:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Ya existe un producto con SKU: {producto.sku}"
            )
        
        return producto_crud.create(db=db, producto_data=producto)
    
    except HTTPException:
        # Re-lanzar HTTPExceptions
        raise
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error de integridad en los datos. Verifica que el SKU sea único."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


@router.get(
    "/", 
    response_model=List[ProductoResponse],
    summary="Listar productos",
    description="""
    Obtener todos los productos del catálogo con paginación opcional.
    
    ## Casos de Prueba:
    
    ### ✅ Casos Exitosos:
    - **Sin parámetros**: Obtener todos los productos (máximo 100)
    - **Con skip=0, limit=5**: Primeros 5 productos
    - **Con skip=5, limit=5**: Siguientes 5 productos
    - **Lista vacía**: Si no hay productos, retorna array vacío []
    
    ### 🧪 Ejemplos de Test:
    1. GET /apiv1/productos/ → Lista todos los productos
    2. GET /apiv1/productos/?skip=0&limit=2 → Primeros 2 productos
    3. GET /apiv1/productos/?skip=2&limit=2 → Productos 3 y 4
    
    ### 📋 Datos de Prueba Disponibles:
    - Pan Francés (ID: 1, SKU: PAN-0001)
    - Croissant (ID: 2, SKU: PAS-0101)
    - Agua Mineral (ID: 3, SKU: BEB-0001)
    - Servilletas (ID: 4, SKU: OTR-0001)
    """
)
def listar_productos(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Listar todos los productos con paginación opcional:
    
    - **skip**: Número de registros a saltar (default: 0)
    - **limit**: Límite de registros a retornar (default: 100)
    """
    productos = producto_crud.get_all(db, skip=skip, limit=limit)
    return productos


@router.get(
    "/{producto_id}", 
    response_model=ProductoResponse,
    summary="Obtener producto por ID",
    description="Consultar un producto específico por su ID"
)
def obtener_producto(
    producto_id: int,
    db: Session = Depends(get_db)
):
    """
    Obtener un producto por su ID:
    
    - **producto_id**: ID único del producto
    """
    producto = producto_crud.get_by_id(db, producto_id=producto_id)
    if producto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {producto_id} no encontrado"
        )
    return producto


@router.put(
    "/{producto_id}", 
    response_model=ProductoResponse,
    summary="Actualizar producto",
    description="Actualizar un producto existente"
)
def actualizar_producto(
    producto_id: int,
    producto_update: ProductoUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualizar un producto existente:
    
    - **producto_id**: ID del producto a actualizar
    - Todos los campos son opcionales en la actualización
    - Solo se actualizarán los campos proporcionados
    """
    try:
        # Verificar si el producto existe
        existing_producto = producto_crud.get_by_id(db, producto_id)
        if not existing_producto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Producto con ID {producto_id} no encontrado"
            )
        
        # Si se actualiza el SKU, verificar que no exista en otro producto
        if producto_update.sku:
            sku_producto = producto_crud.get_by_sku(db, producto_update.sku)
            if sku_producto and sku_producto.id != producto_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Ya existe otro producto con SKU: {producto_update.sku}"
                )
        
        updated_producto = producto_crud.update(
            db=db, 
            producto_id=producto_id, 
            producto_data=producto_update
        )
        
        return updated_producto
    
    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error de integridad en los datos"
        )
    except HTTPException:
        # Re-lanzar HTTPExceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


@router.delete(
    "/{producto_id}", 
    response_model=ProductoResponse,
    summary="Eliminar producto",
    description="Eliminar un producto del catálogo"
)
def eliminar_producto(
    producto_id: int,
    db: Session = Depends(get_db)
):
    """
    Eliminar un producto:
    
    - **producto_id**: ID del producto a eliminar
    - Retorna el producto eliminado
    """
    try:
        producto = producto_crud.delete(db=db, producto_id=producto_id)
        if producto is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Producto con ID {producto_id} no encontrado"
            )
        return producto
    
    except HTTPException:
        # Re-lanzar HTTPExceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error interno del servidor"
        )


# Endpoints adicionales para consultas específicas

@router.get(
    "/categoria/{categoria}",
    response_model=List[ProductoResponse],
    summary="Productos por categoría",
    description="Obtener productos filtrados por categoría"
)
def productos_por_categoria(
    categoria: str,
    db: Session = Depends(get_db)
):
    """
    Obtener productos por categoría:
    
    - **categoria**: Categoría válida (Pan, Pastelería, Bebidas, Otros)
    """
    if categoria not in ["Pan", "Pastelería", "Bebidas", "Otros"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Categoría inválida. Debe ser: Pan, Pastelería, Bebidas, Otros"
        )
    
    productos = producto_crud.get_by_categoria(db, categoria=categoria)
    return productos


@router.get(
    "/disponibles/",
    response_model=List[ProductoResponse],
    summary="Productos disponibles",
    description="Obtener solo productos disponibles"
)
def productos_disponibles(db: Session = Depends(get_db)):
    """
    Obtener productos disponibles:
    
    - Retorna solo productos con disponible=True
    """
    productos = producto_crud.get_disponibles(db)
    return productos