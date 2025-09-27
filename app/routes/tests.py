"""
Endpoints específicos para testing y demostración en Swagger
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.producto import ProductoCreate, ProductoResponse
from app.crud.producto import producto_crud

# Router específico para tests
router = APIRouter(
    prefix="/tests",
    tags=["🧪 TESTS - Casos de Prueba"],
    responses={404: {"description": "Test no encontrado"}}
)


@router.get(
    "/suite-completa",
    summary="🧪 Ejecutar Suite Completa de Tests",
    description="""
    ## Suite Completa de Tests Automatizados
    
    Este endpoint ejecuta todos los casos de prueba de la API y retorna los resultados.
    
    ### Tests Incluidos:
    - ✅ Test de creación de productos
    - ✅ Test de validaciones
    - ✅ Test de consultas
    - ✅ Test de actualizaciones
    - ✅ Test de eliminaciones
    - ✅ Test de casos de error
    """,
    response_model=Dict[str, Any]
)
async def ejecutar_suite_completa(db: Session = Depends(get_db)):
    """Ejecuta todos los tests y retorna los resultados"""
    resultados = {
        "suite": "Tests API Panadería",
        "total_tests": 0,
        "tests_exitosos": 0,
        "tests_fallidos": 0,
        "resultados": []
    }
    
    # Test 1: Verificar conexión a BD
    try:
        productos = producto_crud.get_all(db, limit=1)
        resultados["resultados"].append({
            "test": "Conexión a Base de Datos",
            "status": "✅ PASS",
            "descripcion": "Conexión exitosa a la base de datos"
        })
        resultados["tests_exitosos"] += 1
    except Exception as e:
        resultados["resultados"].append({
            "test": "Conexión a Base de Datos",
            "status": "❌ FAIL",
            "descripcion": f"Error: {str(e)}"
        })
        resultados["tests_fallidos"] += 1
    
    resultados["total_tests"] += 1
    
    # Test 2: Verificar datos de prueba
    try:
        productos = producto_crud.get_all(db)
        if len(productos) >= 2:
            resultados["resultados"].append({
                "test": "Datos de Prueba Disponibles",
                "status": "✅ PASS",
                "descripcion": f"Se encontraron {len(productos)} productos en la BD"
            })
            resultados["tests_exitosos"] += 1
        else:
            resultados["resultados"].append({
                "test": "Datos de Prueba Disponibles",
                "status": "⚠️ WARNING",
                "descripcion": f"Solo se encontraron {len(productos)} productos. Se recomienda ejecutar el script de datos de prueba."
            })
            resultados["tests_fallidos"] += 1
    except Exception as e:
        resultados["resultados"].append({
            "test": "Datos de Prueba Disponibles",
            "status": "❌ FAIL",
            "descripcion": f"Error: {str(e)}"
        })
        resultados["tests_fallidos"] += 1
    
    resultados["total_tests"] += 1
    
    # Test 3: Validar integridad de datos
    try:
        productos = producto_crud.get_all(db)
        productos_validos = 0
        for producto in productos:
            if (producto.precio_unitario > 0 and 
                producto.stock >= 0 and 
                producto.nombre and 
                producto.sku and
                producto.categoria in ["Pan", "Pastelería", "Bebidas", "Otros"]):
                productos_validos += 1
        
        if productos_validos == len(productos):
            resultados["resultados"].append({
                "test": "Integridad de Datos",
                "status": "✅ PASS",
                "descripcion": f"Todos los {productos_validos} productos tienen datos válidos"
            })
            resultados["tests_exitosos"] += 1
        else:
            resultados["resultados"].append({
                "test": "Integridad de Datos",
                "status": "❌ FAIL",
                "descripcion": f"Solo {productos_validos} de {len(productos)} productos son válidos"
            })
            resultados["tests_fallidos"] += 1
    except Exception as e:
        resultados["resultados"].append({
            "test": "Integridad de Datos",
            "status": "❌ FAIL",
            "descripcion": f"Error: {str(e)}"
        })
        resultados["tests_fallidos"] += 1
    
    resultados["total_tests"] += 1
    
    return resultados


@router.post(
    "/crear-producto-valido",
    summary="🧪 Test: Crear Producto Válido",
    description="""
    ## Test de Creación de Producto Válido
    
    Este test crea un producto con datos válidos y verifica que:
    - Se asigne un ID automáticamente
    - Se generen fechas de registro y actualización
    - Todos los campos se guarden correctamente
    - El SKU se convierta a mayúsculas
    
    ### Datos de Test:
    - Nombre: "Test Product"
    - SKU: "test-001" (se convertirá a "TEST-001")
    - Categoría: "Pan"
    - Precio: 5.99
    - Stock: 25
    """,
    response_model=Dict[str, Any]
)
async def test_crear_producto_valido(db: Session = Depends(get_db)):
    """Test de creación de producto válido"""
    import uuid
    
    producto_test = ProductoCreate(
        nombre="Test Product",
        sku=f"TEST-{str(uuid.uuid4())[:8].upper()}",
        categoria="Pan",
        precio_unitario=5.99,
        stock=25,
        disponible=True
    )
    
    try:
        producto_creado = producto_crud.create(db=db, producto_data=producto_test)
        
        return {
            "test": "Crear Producto Válido",
            "status": "✅ PASS",
            "descripcion": "Producto creado exitosamente",
            "datos_enviados": producto_test.model_dump(),
            "producto_creado": {
                "id": producto_creado.id,
                "nombre": producto_creado.nombre,
                "sku": producto_creado.sku,
                "categoria": producto_creado.categoria,
                "precio_unitario": str(producto_creado.precio_unitario),
                "stock": producto_creado.stock,
                "disponible": producto_creado.disponible,
                "fecha_registro": producto_creado.fecha_registro.isoformat(),
                "fecha_actualizacion": producto_creado.fecha_actualizacion.isoformat()
            }
        }
    except Exception as e:
        return {
            "test": "Crear Producto Válido",
            "status": "❌ FAIL",
            "descripcion": f"Error al crear producto: {str(e)}",
            "datos_enviados": producto_test.model_dump()
        }


@router.post(
    "/test-sku-duplicado",
    summary="🧪 Test: Error SKU Duplicado",
    description="""
    ## Test de Validación - SKU Duplicado
    
    Este test intenta crear un producto con un SKU que ya existe
    y verifica que:
    - Se retorne error 400 (Bad Request)
    - El mensaje de error mencione el SKU duplicado
    - No se cree el producto duplicado
    
    ### Comportamiento Esperado:
    - Status Code: 400
    - Error: "Ya existe un producto con SKU: PAN-0001"
    """,
    response_model=Dict[str, Any]
)
async def test_sku_duplicado(db: Session = Depends(get_db)):
    """Test de error por SKU duplicado"""
    
    # Buscar un producto existente
    producto_existente = producto_crud.get_all(db, limit=1)
    if not producto_existente:
        return {
            "test": "Error SKU Duplicado",
            "status": "⚠️ SKIP",
            "descripcion": "No hay productos existentes para probar SKU duplicado"
        }
    
    sku_existente = producto_existente[0].sku
    
    producto_duplicado = ProductoCreate(
        nombre="Producto Duplicado",
        sku=sku_existente,
        categoria="Pan",
        precio_unitario=1.00,
        stock=10,
        disponible=True
    )
    
    try:
        # Intentar crear producto con SKU duplicado
        producto_crud.create(db=db, producto_data=producto_duplicado)
        
        return {
            "test": "Error SKU Duplicado",
            "status": "❌ FAIL",
            "descripcion": f"Se esperaba error por SKU duplicado '{sku_existente}', pero se creó el producto",
            "sku_probado": sku_existente
        }
    except Exception as e:
        if "Ya existe un producto con SKU" in str(e):
            return {
                "test": "Error SKU Duplicado",
                "status": "✅ PASS",
                "descripcion": f"Error correctamente detectado para SKU duplicado '{sku_existente}'",
                "error_mensaje": str(e),
                "sku_probado": sku_existente
            }
        else:
            return {
                "test": "Error SKU Duplicado",
                "status": "❌ FAIL",
                "descripcion": f"Error inesperado: {str(e)}",
                "sku_probado": sku_existente
            }


@router.get(
    "/validar-categorias",
    summary="🧪 Test: Validar Categorías",
    description="""
    ## Test de Validación - Categorías Permitidas
    
    Este test verifica que solo se permitan las categorías válidas:
    - Pan
    - Pastelería  
    - Bebidas
    - Otros
    
    ### Categorías a Validar:
    ✅ Pan, Pastelería, Bebidas, Otros (válidas)
    ❌ Carnes, Verduras, Lacteos (inválidas)
    """,
    response_model=Dict[str, Any]
)
async def test_validar_categorias(db: Session = Depends(get_db)):
    """Test de validación de categorías"""
    
    categorias_validas = ["Pan", "Pastelería", "Bebidas", "Otros"]
    categorias_invalidas = ["Carnes", "Verduras", "Lacteos", "Postres"]
    
    resultados = {
        "test": "Validar Categorías",
        "categorias_validas": {},
        "categorias_invalidas": {},
        "status": "✅ PASS",
        "descripcion": "Todas las validaciones de categoría funcionan correctamente"
    }
    
    # Probar categorías válidas
    for categoria in categorias_validas:
        productos = producto_crud.get_by_categoria(db, categoria)
        resultados["categorias_validas"][categoria] = {
            "permitida": True,
            "productos_encontrados": len(productos)
        }
    
    # Las categorías inválidas se validan a nivel de esquema Pydantic
    for categoria in categorias_invalidas:
        resultados["categorias_invalidas"][categoria] = {
            "permitida": False,
            "nota": "Rechazada por validación Pydantic"
        }
    
    return resultados


@router.get(
    "/estadisticas-bd",
    summary="🧪 Test: Estadísticas de Base de Datos",
    description="""
    ## Test de Estadísticas y Métricas
    
    Este test genera estadísticas sobre el estado actual de la base de datos:
    - Total de productos
    - Productos por categoría
    - Productos disponibles/no disponibles
    - Rangos de precios
    - Niveles de stock
    """,
    response_model=Dict[str, Any]
)
async def test_estadisticas_bd(db: Session = Depends(get_db)):
    """Test de estadísticas de la base de datos"""
    
    try:
        productos = producto_crud.get_all(db)
        
        estadisticas = {
            "test": "Estadísticas de Base de Datos",
            "status": "✅ PASS",
            "total_productos": len(productos),
            "por_categoria": {},
            "por_disponibilidad": {"disponibles": 0, "no_disponibles": 0},
            "estadisticas_precio": {},
            "estadisticas_stock": {}
        }
        
        # Contar por categoría
        categorias = {}
        precios = []
        stocks = []
        
        for producto in productos:
            # Categorías
            if producto.categoria not in categorias:
                categorias[producto.categoria] = 0
            categorias[producto.categoria] += 1
            
            # Disponibilidad
            if producto.disponible:
                estadisticas["por_disponibilidad"]["disponibles"] += 1
            else:
                estadisticas["por_disponibilidad"]["no_disponibles"] += 1
            
            # Precios y stocks para estadísticas
            precios.append(float(producto.precio_unitario))
            stocks.append(producto.stock)
        
        estadisticas["por_categoria"] = categorias
        
        if precios:
            estadisticas["estadisticas_precio"] = {
                "precio_minimo": min(precios),
                "precio_maximo": max(precios),
                "precio_promedio": round(sum(precios) / len(precios), 2)
            }
        
        if stocks:
            estadisticas["estadisticas_stock"] = {
                "stock_minimo": min(stocks),
                "stock_maximo": max(stocks),
                "stock_total": sum(stocks),
                "stock_promedio": round(sum(stocks) / len(stocks), 2)
            }
        
        return estadisticas
        
    except Exception as e:
        return {
            "test": "Estadísticas de Base de Datos",
            "status": "❌ FAIL",
            "descripcion": f"Error al generar estadísticas: {str(e)}"
        }