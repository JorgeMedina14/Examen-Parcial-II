"""
Archivo de inicialización para el paquete routes
"""
from .productos import router as productos_router
from .tests import router as tests_router

__all__ = ["productos_router", "tests_router"]