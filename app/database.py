"""
Configuración de base de datos con SQLAlchemy
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# URL de conexión - usando SQLite para pruebas rápidas
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "sqlite:///./panaderia.db"
)

# Crear engine de SQLAlchemy
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Crear SessionLocal para transacciones de BD
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class para modelos
Base = declarative_base()

def get_db():
    """
    Dependency para obtener sesión de BD
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()