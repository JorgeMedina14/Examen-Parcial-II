"""
Script para insertar datos de prueba en la base de datos
"""
import sys
import os
from decimal import Decimal

# Agregar el directorio raíz al path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.producto import Producto


def create_sample_data():
    """
    Crear datos de prueba según especificación
    """
    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)
    
    # Crear sesión
    db: Session = SessionLocal()
    
    try:
        # Verificar si ya existen datos
        existing_count = db.query(Producto).count()
        if existing_count > 0:
            print(f"Ya existen {existing_count} productos en la base de datos.")
            response = input("¿Desea agregar los datos de prueba de todas formas? (y/n): ")
            if response.lower() != 'y':
                print("Operación cancelada.")
                return
        
        # Datos de prueba según especificación
        productos_prueba = [
            {
                "nombre": "Pan Francés",
                "sku": "PAN-0001",
                "categoria": "Pan",
                "precio_unitario": Decimal("1.25"),
                "stock": 120,
                "disponible": True
            },
            {
                "nombre": "Croissant",
                "sku": "PAS-0101",
                "categoria": "Pastelería",
                "precio_unitario": Decimal("2.75"),
                "stock": 60,
                "disponible": True
            },
            # Datos adicionales para mejor testing
            {
                "nombre": "Agua Mineral",
                "sku": "BEB-0001",
                "categoria": "Bebidas",
                "precio_unitario": Decimal("0.75"),
                "stock": 200,
                "disponible": True
            },
            {
                "nombre": "Servilletas",
                "sku": "OTR-0001",
                "categoria": "Otros",
                "precio_unitario": Decimal("0.50"),
                "stock": 500,
                "disponible": True
            },
            {
                "nombre": "Pan Integral",
                "sku": "PAN-0002",
                "categoria": "Pan",
                "precio_unitario": Decimal("1.50"),
                "stock": 80,
                "disponible": True
            },
            {
                "nombre": "Tarta de Chocolate",
                "sku": "PAS-0102",
                "categoria": "Pastelería",
                "precio_unitario": Decimal("15.99"),
                "stock": 5,
                "disponible": False  # Producto no disponible para testing
            }
        ]
        
        productos_creados = 0
        productos_saltados = 0
        
        for producto_data in productos_prueba:
            # Verificar si ya existe un producto con ese SKU
            existing_producto = db.query(Producto).filter(
                Producto.sku == producto_data["sku"]
            ).first()
            
            if existing_producto:
                print(f"⚠️  Producto con SKU {producto_data['sku']} ya existe, saltando...")
                productos_saltados += 1
                continue
            
            # Crear nuevo producto
            producto = Producto(**producto_data)
            db.add(producto)
            productos_creados += 1
            print(f"✅ Creado: {producto_data['nombre']} ({producto_data['sku']})")
        
        # Guardar cambios
        db.commit()
        print(f"\n🎉 Datos de prueba insertados exitosamente!")
        print(f"   - Productos creados: {productos_creados}")
        print(f"   - Productos saltados: {productos_saltados}")
        
        # Mostrar resumen
        total_productos = db.query(Producto).count()
        print(f"   - Total productos en BD: {total_productos}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error al insertar datos de prueba: {str(e)}")
    finally:
        db.close()


def show_all_products():
    """
    Mostrar todos los productos en la base de datos
    """
    db: Session = SessionLocal()
    
    try:
        productos = db.query(Producto).all()
        
        if not productos:
            print("📭 No hay productos en la base de datos.")
            return
        
        print(f"\n📦 Productos en la base de datos ({len(productos)}):")
        print("-" * 80)
        print(f"{'ID':<3} {'SKU':<10} {'Nombre':<20} {'Categoría':<12} {'Precio':<8} {'Stock':<6} {'Disp.'}")
        print("-" * 80)
        
        for producto in productos:
            disponible = "Sí" if producto.disponible else "No"
            print(f"{producto.id:<3} {producto.sku:<10} {producto.nombre[:20]:<20} "
                  f"{producto.categoria:<12} ${producto.precio_unitario:<7} "
                  f"{producto.stock:<6} {disponible}")
        
    except Exception as e:
        print(f"❌ Error al consultar productos: {str(e)}")
    finally:
        db.close()


def clear_all_data():
    """
    Limpiar todos los datos de la base de datos
    """
    response = input("⚠️  ¿Está seguro de que desea eliminar todos los productos? (escriba 'CONFIRMAR'): ")
    if response != 'CONFIRMAR':
        print("Operación cancelada.")
        return
    
    db: Session = SessionLocal()
    
    try:
        count = db.query(Producto).count()
        db.query(Producto).delete()
        db.commit()
        print(f"🗑️  Se eliminaron {count} productos de la base de datos.")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error al limpiar datos: {str(e)}")
    finally:
        db.close()


def main():
    """
    Función principal con menú interactivo
    """
    print("🍞 Script de Gestión de Datos de Prueba - API Panadería")
    print("=" * 55)
    
    while True:
        print("\nOpciones disponibles:")
        print("1. Insertar datos de prueba")
        print("2. Mostrar todos los productos")
        print("3. Limpiar todos los datos")
        print("4. Salir")
        
        try:
            opcion = input("\nSeleccione una opción (1-4): ").strip()
            
            if opcion == "1":
                create_sample_data()
            elif opcion == "2":
                show_all_products()
            elif opcion == "3":
                clear_all_data()
            elif opcion == "4":
                print("👋 ¡Hasta luego!")
                break
            else:
                print("❌ Opción inválida. Seleccione 1, 2, 3 o 4.")
                
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"❌ Error inesperado: {str(e)}")


if __name__ == "__main__":
    main()