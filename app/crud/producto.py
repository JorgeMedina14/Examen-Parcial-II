"""
Operaciones CRUD para la entidad Producto
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.producto import Producto
from app.schemas.producto import ProductoCreate, ProductoUpdate


class ProductoCRUD:
    """
    Clase para operaciones CRUD de Producto
    """
    
    def create(self, db: Session, producto_data: ProductoCreate) -> Producto:
        """
        Crear un nuevo producto
        
        Args:
            db: Sesión de base de datos
            producto_data: Datos del producto a crear
            
        Returns:
            Producto: Producto creado
            
        Raises:
            IntegrityError: Si hay violación de restricciones (ej. SKU duplicado)
        """
        # Convertir Pydantic model a dict
        producto_dict = producto_data.model_dump()
        
        # Crear instancia del modelo
        db_producto = Producto(**producto_dict)
        
        try:
            db.add(db_producto)
            db.commit()
            db.refresh(db_producto)
            return db_producto
        except IntegrityError as e:
            db.rollback()
            # Re-lanzar para manejo en el endpoint
            raise e
    
    def get_by_id(self, db: Session, producto_id: int) -> Optional[Producto]:
        """
        Obtener producto por ID
        
        Args:
            db: Sesión de base de datos
            producto_id: ID del producto
            
        Returns:
            Optional[Producto]: Producto encontrado o None
        """
        return db.query(Producto).filter(Producto.id == producto_id).first()
    
    def get_by_sku(self, db: Session, sku: str) -> Optional[Producto]:
        """
        Obtener producto por SKU
        
        Args:
            db: Sesión de base de datos
            sku: SKU del producto
            
        Returns:
            Optional[Producto]: Producto encontrado o None
        """
        return db.query(Producto).filter(Producto.sku == sku).first()
    
    def get_all(self, db: Session, skip: int = 0, limit: int = 100) -> List[Producto]:
        """
        Obtener todos los productos con paginación
        
        Args:
            db: Sesión de base de datos
            skip: Número de registros a saltar
            limit: Límite de registros a retornar
            
        Returns:
            List[Producto]: Lista de productos
        """
        return db.query(Producto).offset(skip).limit(limit).all()
    
    def update(self, db: Session, producto_id: int, producto_data: ProductoUpdate) -> Optional[Producto]:
        """
        Actualizar un producto existente
        
        Args:
            db: Sesión de base de datos
            producto_id: ID del producto a actualizar
            producto_data: Datos de actualización
            
        Returns:
            Optional[Producto]: Producto actualizado o None si no existe
            
        Raises:
            IntegrityError: Si hay violación de restricciones
        """
        # Buscar el producto
        db_producto = self.get_by_id(db, producto_id)
        if not db_producto:
            return None
        
        # Actualizar solo los campos proporcionados
        update_data = producto_data.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_producto, field, value)
        
        try:
            db.commit()
            db.refresh(db_producto)
            return db_producto
        except IntegrityError as e:
            db.rollback()
            raise e
    
    def delete(self, db: Session, producto_id: int) -> Optional[Producto]:
        """
        Eliminar un producto
        
        Args:
            db: Sesión de base de datos
            producto_id: ID del producto a eliminar
            
        Returns:
            Optional[Producto]: Producto eliminado o None si no existía
        """
        db_producto = self.get_by_id(db, producto_id)
        if not db_producto:
            return None
        
        db.delete(db_producto)
        db.commit()
        return db_producto
    
    def get_by_categoria(self, db: Session, categoria: str) -> List[Producto]:
        """
        Obtener productos por categoría
        
        Args:
            db: Sesión de base de datos
            categoria: Categoría de productos
            
        Returns:
            List[Producto]: Lista de productos de la categoría
        """
        return db.query(Producto).filter(Producto.categoria == categoria).all()
    
    def get_disponibles(self, db: Session) -> List[Producto]:
        """
        Obtener productos disponibles
        
        Args:
            db: Sesión de base de datos
            
        Returns:
            List[Producto]: Lista de productos disponibles
        """
        return db.query(Producto).filter(Producto.disponible == True).all()


# Instancia singleton del CRUD
producto_crud = ProductoCRUD()