"""
Configuración de fixtures para tests
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import get_db, Base

# URL de base de datos en memoria para tests
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

# Crear engine para tests
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override de la dependencia de base de datos para tests"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# Override de la dependencia
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def db_engine():
    """Fixture del engine de base de datos"""
    return engine


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Fixture de sesión de base de datos para cada test"""
    # Crear tablas
    Base.metadata.create_all(bind=db_engine)
    
    # Crear sesión
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    # Cleanup
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client():
    """Fixture del cliente de test"""
    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)
    
    with TestClient(app) as test_client:
        yield test_client
    
    # Limpiar después del test
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_producto_data():
    """Fixture con datos de producto de prueba"""
    return {
        "nombre": "Pan Francés",
        "sku": "PAN-0001",
        "categoria": "Pan",
        "precio_unitario": 1.25,
        "stock": 120,
        "disponible": True
    }


@pytest.fixture
def sample_producto_data_2():
    """Fixture con segundo producto de prueba"""
    return {
        "nombre": "Croissant",
        "sku": "PAS-0101",
        "categoria": "Pastelería",
        "precio_unitario": 2.75,
        "stock": 60,
        "disponible": True
    }