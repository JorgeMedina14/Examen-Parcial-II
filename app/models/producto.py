"""
Modelo SQLAlchemy para la entidad Producto
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, CheckConstraint
from sqlalchemy.sql import func
from app.database import Base


class Producto(Base):
    """
    Modelo para la tabla productos
    
    Reglas de negocio:
    - id: autoincremental
    - nombre: obligatorio (≤150)
    - sku: único (ej. PAN-0001)
    - categoria: "Pan"|"Pastelería"|"Bebidas"|"Otros"
    - precio_unitario: >0 (2 decimales)
    - stock: ≥0
    - disponible: bool (def. true)
    - fecha_registro: auto (NOW)
    - fecha_actualizacion: auto en update
    """
    __tablename__ = "productos"
    
    # Columnas
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(150), nullable=False, comment="Nombre del producto")
    sku = Column(String(50), unique=True, nullable=False, index=True, comment="SKU único del producto")
    categoria = Column(
        String(20), 
        nullable=False, 
        comment="Categoría: Pan, Pastelería, Bebidas, Otros"
    )
    precio_unitario = Column(
        Numeric(10, 2), 
        nullable=False, 
        comment="Precio unitario con 2 decimales"
    )
    stock = Column(Integer, nullable=False, default=0, comment="Cantidad en stock")
    disponible = Column(Boolean, nullable=False, default=True, comment="Producto disponible")
    fecha_registro = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        nullable=False,
        comment="Fecha de registro automática"
    )
    fecha_actualizacion = Column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now(),
        nullable=False,
        comment="Fecha de actualización automática"
    )
    
    # Restricciones de validación
    __table_args__ = (
        CheckConstraint('precio_unitario > 0', name='check_precio_positivo'),
        CheckConstraint('stock >= 0', name='check_stock_no_negativo'),
        CheckConstraint(
            "categoria IN ('Pan', 'Pastelería', 'Bebidas', 'Otros')", 
            name='check_categoria_valida'
        ),
    )
    
    def __repr__(self):
        return f"<Producto(id={self.id}, nombre='{self.nombre}', sku='{self.sku}')>"