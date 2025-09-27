"""
Tests unitarios para los endpoints de productos
"""
import pytest
from fastapi import status
from decimal import Decimal


class TestProductosCRUD:
    """Tests para operaciones CRUD de productos"""
    
    def test_crear_producto(self, client, sample_producto_data):
        """Test crear producto exitosamente"""
        response = client.post("/apiv1/productos/", json=sample_producto_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["nombre"] == sample_producto_data["nombre"]
        assert data["sku"] == sample_producto_data["sku"]
        assert data["categoria"] == sample_producto_data["categoria"]
        assert float(data["precio_unitario"]) == sample_producto_data["precio_unitario"]
        assert data["stock"] == sample_producto_data["stock"]
        assert data["disponible"] == sample_producto_data["disponible"]
        assert "id" in data
        assert "fecha_registro" in data
        assert "fecha_actualizacion" in data
    
    def test_crear_producto_sku_duplicado(self, client, sample_producto_data):
        """Test error al crear producto con SKU duplicado"""
        # Crear primer producto
        client.post("/apiv1/productos/", json=sample_producto_data)
        
        # Intentar crear segundo producto con mismo SKU
        response = client.post("/apiv1/productos/", json=sample_producto_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Ya existe un producto con SKU" in response.json()["detail"]
    
    def test_crear_producto_datos_invalidos(self, client):
        """Test validaciones al crear producto"""
        # Precio negativo
        producto_invalid = {
            "nombre": "Test",
            "sku": "TEST-001",
            "categoria": "Pan",
            "precio_unitario": -1.0,
            "stock": 10
        }
        response = client.post("/apiv1/productos/", json=producto_invalid)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Categoría inválida
        producto_invalid["precio_unitario"] = 1.0
        producto_invalid["categoria"] = "Categoría Inválida"
        response = client.post("/apiv1/productos/", json=producto_invalid)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Stock negativo
        producto_invalid["categoria"] = "Pan"
        producto_invalid["stock"] = -5
        response = client.post("/apiv1/productos/", json=producto_invalid)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_listar_productos_vacio(self, client):
        """Test listar productos cuando no hay ninguno"""
        response = client.get("/apiv1/productos/")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []
    
    def test_listar_productos(self, client, sample_producto_data, sample_producto_data_2):
        """Test listar productos existentes"""
        # Crear productos
        client.post("/apiv1/productos/", json=sample_producto_data)
        client.post("/apiv1/productos/", json=sample_producto_data_2)
        
        # Listar productos
        response = client.get("/apiv1/productos/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2
        assert data[0]["nombre"] == sample_producto_data["nombre"]
        assert data[1]["nombre"] == sample_producto_data_2["nombre"]
    
    def test_obtener_producto_por_id(self, client, sample_producto_data):
        """Test obtener producto por ID"""
        # Crear producto
        create_response = client.post("/apiv1/productos/", json=sample_producto_data)
        producto_id = create_response.json()["id"]
        
        # Obtener producto
        response = client.get(f"/apiv1/productos/{producto_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == producto_id
        assert data["nombre"] == sample_producto_data["nombre"]
    
    def test_obtener_producto_no_existente(self, client):
        """Test error al obtener producto que no existe"""
        response = client.get("/apiv1/productos/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "no encontrado" in response.json()["detail"]
    
    def test_actualizar_producto(self, client, sample_producto_data):
        """Test actualizar producto exitosamente"""
        # Crear producto
        create_response = client.post("/apiv1/productos/", json=sample_producto_data)
        producto_id = create_response.json()["id"]
        
        # Datos de actualización
        update_data = {
            "nombre": "Pan Francés Actualizado",
            "precio_unitario": 1.50,
            "stock": 100
        }
        
        # Actualizar producto
        response = client.put(f"/apiv1/productos/{producto_id}", json=update_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["nombre"] == update_data["nombre"]
        assert float(data["precio_unitario"]) == update_data["precio_unitario"]
        assert data["stock"] == update_data["stock"]
        # Verificar que otros campos no cambiaron
        assert data["sku"] == sample_producto_data["sku"]
        assert data["categoria"] == sample_producto_data["categoria"]
    
    def test_actualizar_producto_no_existente(self, client):
        """Test error al actualizar producto que no existe"""
        update_data = {"nombre": "Producto Actualizado"}
        response = client.put("/apiv1/productos/999", json=update_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_actualizar_producto_sku_duplicado(self, client, sample_producto_data, sample_producto_data_2):
        """Test error al actualizar con SKU duplicado"""
        # Crear dos productos
        create_response_1 = client.post("/apiv1/productos/", json=sample_producto_data)
        create_response_2 = client.post("/apiv1/productos/", json=sample_producto_data_2)
        
        producto_id_2 = create_response_2.json()["id"]
        
        # Intentar actualizar segundo producto con SKU del primero
        update_data = {"sku": sample_producto_data["sku"]}
        response = client.put(f"/apiv1/productos/{producto_id_2}", json=update_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Ya existe otro producto con SKU" in response.json()["detail"]
    
    def test_eliminar_producto(self, client, sample_producto_data):
        """Test eliminar producto exitosamente"""
        # Crear producto
        create_response = client.post("/apiv1/productos/", json=sample_producto_data)
        producto_id = create_response.json()["id"]
        
        # Eliminar producto
        response = client.delete(f"/apiv1/productos/{producto_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == producto_id
        
        # Verificar que ya no existe
        get_response = client.get(f"/apiv1/productos/{producto_id}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_eliminar_producto_no_existente(self, client):
        """Test error al eliminar producto que no existe"""
        response = client.delete("/apiv1/productos/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestProductosConsultasEspeciales:
    """Tests para consultas especiales de productos"""
    
    def test_productos_por_categoria(self, client, sample_producto_data, sample_producto_data_2):
        """Test filtrar productos por categoría"""
        # Crear productos de diferentes categorías
        client.post("/apiv1/productos/", json=sample_producto_data)  # Pan
        client.post("/apiv1/productos/", json=sample_producto_data_2)  # Pastelería
        
        # Obtener productos de categoría Pan
        response = client.get("/apiv1/productos/categoria/Pan")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["categoria"] == "Pan"
    
    def test_productos_categoria_invalida(self, client):
        """Test error con categoría inválida"""
        response = client.get("/apiv1/productos/categoria/CategoriaInvalida")
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Categoría inválida" in response.json()["detail"]
    
    def test_productos_disponibles(self, client, sample_producto_data):
        """Test obtener solo productos disponibles"""
        # Crear producto disponible
        client.post("/apiv1/productos/", json=sample_producto_data)
        
        # Crear producto no disponible
        producto_no_disponible = sample_producto_data.copy()
        producto_no_disponible["sku"] = "PAN-0002"
        producto_no_disponible["disponible"] = False
        client.post("/apiv1/productos/", json=producto_no_disponible)
        
        # Obtener productos disponibles
        response = client.get("/apiv1/productos/disponibles/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["disponible"] == True


class TestHealthEndpoint:
    """Tests para endpoint de salud"""
    
    def test_health_check(self, client):
        """Test endpoint de salud"""
        response = client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"
        assert "message" in data
        assert "version" in data
    
    def test_root_redirect(self, client):
        """Test redirección desde raíz"""
        response = client.get("/", follow_redirects=False)
        
        assert response.status_code == status.HTTP_307_TEMPORARY_REDIRECT
        assert response.headers["location"] == "/docs"