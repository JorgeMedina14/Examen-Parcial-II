"""
Esquemas Pydantic para validación de datos de Producto
"""
from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


class ProductoBase(BaseModel):
    """Schema base para Producto"""
    nombre: str = Field(..., max_length=150, description="Nombre del producto")
    sku: str = Field(..., max_length=50, description="SKU único del producto")
    categoria: Literal["Pan", "Pastelería", "Bebidas", "Otros"] = Field(
        ..., description="Categoría del producto"
    )
    precio_unitario: Decimal = Field(
        ..., gt=0, description="Precio unitario mayor a 0"
    )
    stock: int = Field(..., ge=0, description="Stock disponible (≥0)")
    disponible: bool = Field(default=True, description="Producto disponible")


class ProductoCreate(ProductoBase):
    """Schema para crear un producto"""
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "nombre": "Pan Francés",
                    "sku": "PAN-0001",
                    "categoria": "Pan",
                    "precio_unitario": 1.25,
                    "stock": 120,
                    "disponible": True
                },
                {
                    "nombre": "Croissant",
                    "sku": "PAS-0101",
                    "categoria": "Pastelería",
                    "precio_unitario": 2.75,
                    "stock": 60,
                    "disponible": True
                },
                {
                    "nombre": "Café Americano",
                    "sku": "BEB-0001",
                    "categoria": "Bebidas",
                    "precio_unitario": 3.50,
                    "stock": 100,
                    "disponible": True
                },
                {
                    "nombre": "Servilletas",
                    "sku": "OTR-0001",
                    "categoria": "Otros",
                    "precio_unitario": 0.50,
                    "stock": 500,
                    "disponible": True
                }
            ]
        }
    }
    
    @field_validator('precio_unitario')
    def validate_precio(cls, v):
        """Validar que el precio tenga máximo 2 decimales"""
        if v <= 0:
            raise ValueError('El precio debe ser mayor a 0')
        return round(v, 2)
    
    @field_validator('sku')
    def validate_sku_format(cls, v):
        """Validar formato básico del SKU"""
        if not v or len(v.strip()) == 0:
            raise ValueError('SKU no puede estar vacío')
        return v.strip().upper()
    
    @field_validator('nombre')
    def validate_nombre(cls, v):
        """Validar que el nombre no esté vacío"""
        if not v or len(v.strip()) == 0:
            raise ValueError('El nombre no puede estar vacío')
        return v.strip()


class ProductoUpdate(BaseModel):
    """Schema para actualizar un producto (campos opcionales)"""
    nombre: Optional[str] = Field(None, max_length=150, description="Nombre del producto")
    sku: Optional[str] = Field(None, max_length=50, description="SKU único del producto")
    categoria: Optional[Literal["Pan", "Pastelería", "Bebidas", "Otros"]] = Field(
        None, description="Categoría del producto"
    )
    precio_unitario: Optional[Decimal] = Field(
        None, gt=0, description="Precio unitario mayor a 0"
    )
    stock: Optional[int] = Field(None, ge=0, description="Stock disponible (≥0)")
    disponible: Optional[bool] = Field(None, description="Producto disponible")
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "nombre": "Pan Francés Actualizado",
                    "precio_unitario": 1.75
                },
                {
                    "stock": 80,
                    "disponible": False
                },
                {
                    "categoria": "Pastelería",
                    "precio_unitario": 3.25,
                    "stock": 45
                }
            ]
        }
    }
    
    @field_validator('precio_unitario')
    def validate_precio(cls, v):
        """Validar que el precio tenga máximo 2 decimales"""
        if v is not None and v <= 0:
            raise ValueError('El precio debe ser mayor a 0')
        return round(v, 2) if v is not None else v
    
    @field_validator('sku')
    def validate_sku_format(cls, v):
        """Validar formato básico del SKU"""
        if v is not None and (not v or len(v.strip()) == 0):
            raise ValueError('SKU no puede estar vacío')
        return v.strip().upper() if v is not None else v
    
    @field_validator('nombre')
    def validate_nombre(cls, v):
        """Validar que el nombre no esté vacío"""
        if v is not None and (not v or len(v.strip()) == 0):
            raise ValueError('El nombre no puede estar vacío')
        return v.strip() if v is not None else v


class ProductoResponse(ProductoBase):
    """Schema para respuesta de Producto"""
    id: int = Field(..., description="ID único del producto")
    fecha_registro: datetime = Field(..., description="Fecha de registro")
    fecha_actualizacion: datetime = Field(..., description="Fecha de última actualización")
    
    class Config:
        from_attributes = True  # Para SQLAlchemy 2.0