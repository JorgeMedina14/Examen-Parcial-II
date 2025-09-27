"""
Aplicación principal FastAPI para la gestión de productos de panadería
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import uvicorn

from app.routes.productos import router as productos_router
from app.routes.tests import router as tests_router
from app.database import engine, Base

# Crear las tablas en la base de datos
Base.metadata.create_all(bind=engine)

# Crear instancia de FastAPI
app = FastAPI(
    title="API Panadería - Gestión de Productos",
    description="""
    API REST para gestionar el catálogo de productos de una panadería.
    
    ## Funcionalidades
    
    * **Crear productos**: Agregar nuevos productos al catálogo
    * **Consultar productos**: Obtener información de productos por ID o listar todos
    * **Actualizar productos**: Modificar información de productos existentes
    * **Eliminar productos**: Remover productos del catálogo
    * **Filtros**: Consultar productos por categoría o disponibilidad
    
    ## Categorías válidas
    
    - Pan
    - Pastelería
    - Bebidas
    - Otros
    
    ## Validaciones
    
    - SKU único en todo el sistema
    - Precio unitario mayor a 0 con máximo 2 decimales
    - Stock no negativo
    - Nombre obligatorio (máximo 150 caracteres)
    - Categoría debe ser una de las válidas
    """,
    version="1.0.0",
    contact={
        "name": "Desarrollador API Panadería",
        "email": "dev@panaderia.com",
    },
    license_info={
        "name": "MIT",
    },
)

# Configurar CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rutas
app.include_router(productos_router)
app.include_router(tests_router)

# Endpoint raíz - redireccionar a documentación
@app.get("/", include_in_schema=False)
async def root():
    """Redireccionar a la documentación de la API"""
    return RedirectResponse(url="/docs")

# Endpoint de salud
@app.get("/health", tags=["health"])
async def health_check():
    """
    Endpoint de verificación de salud de la API
    """
    return {
        "status": "healthy",
        "message": "API Panadería funcionando correctamente",
        "version": "1.0.0"
    }

# Manejo global de errores se maneja automáticamente por FastAPI

if __name__ == "__main__":
    # Ejecutar la aplicación con uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )