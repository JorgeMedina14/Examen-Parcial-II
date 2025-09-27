# 🥖 Bakery API - Sistema de Gestión de Productos de Panadería

Una API REST moderna y completa construida con FastAPI para gestionar el catálogo de productos de una panadería. Incluye operaciones CRUD completas, validaciones robustas, documentación automática con Swagger, y una suite completa de pruebas ejecutables desde la interfaz web.

## ✨ Características

- 🚀 **FastAPI**: Framework moderno y rápido para APIs REST
- 🗄️ **SQLAlchemy**: ORM potente con soporte SQLite para desarrollo rápido
- 📊 **Migraciones**: Gestión de base de datos con Alembic
- ✅ **Validaciones**: Validación de datos con Pydantic V2
- 🧪 **Testing**: Suite completa de 17+ pruebas unitarias (100% pasan)
- 📚 **Documentación**: Swagger UI interactiva con sección dedicada de pruebas
- 🔍 **Endpoints de Test**: Pruebas ejecutables directamente desde Swagger UI
- 🎯 **Tests en Swagger**: Sección completa de TESTS visible en la documentación

## 🛠️ Tecnologías

- **Python 3.12+**
- **FastAPI 0.104.1** - Framework web moderno y rápido
- **SQLite** - Base de datos ligera para desarrollo (fácil migración a PostgreSQL)
- **SQLAlchemy 2.0.23** - ORM para Python con sintaxis moderna
- **Pydantic 2.5.1** - Validación de datos con sintaxis V2
- **Alembic 1.12.1** - Migraciones de base de datos
- **Pytest 7.4.3** - Framework de testing avanzado
- **Uvicorn** - Servidor ASGI de alto rendimiento
- **Pydantic** - Validación de datos

## 📋 Requisitos

- Python 3.8+
- PostgreSQL 12+
- pip

## 🚀 Instalación Rápida

### 1. Clonar el repositorio
```bash
git clone <url-del-repositorio>
cd ParcialII
```

### 2. Instalar dependencias
```bash
# Opción 1: Usando Makefile (recomendado)
make install

# Opción 2: Manual
pip install -r requirements.txt
```

### 3. Configurar base de datos
```bash
# Crear base de datos PostgreSQL
createdb panaderia_db

# Copiar archivo de configuración
cp .env.example .env
# Editar .env con tus credenciales de PostgreSQL
```

### 4. Ejecutar migraciones
```bash
# Opción 1: Usando Makefile
make migrate

# Opción 2: Manual
alembic upgrade head
```

### 5. Insertar datos de prueba
```bash
# Opción 1: Usando Makefile
make seed

# Opción 2: Manual
python scripts/seed_data.py
```

### 6. Ejecutar la aplicación
```bash
# Opción 1: Usando Makefile
make run

# Opción 2: Manual
uvicorn app.main:app --reload
```

## 📖 Documentación de la API

Una vez que la aplicación esté ejecutándose:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🧪 Ejecutar Tests

```bash
# Todos los tests
make test

# Tests con cobertura
make test-cov

# Solo tests de endpoints
make test-endpoints
```

## 🗄️ Estructura del Proyecto

```
ParcialII/
├── app/
│   ├── __init__.py
│   ├── main.py              # Aplicación FastAPI principal
│   ├── database.py          # Configuración de BD
│   ├── models/             
│   │   ├── __init__.py
│   │   └── producto.py      # Modelo SQLAlchemy
│   ├── schemas/            
│   │   ├── __init__.py
│   │   └── producto.py      # Esquemas Pydantic
│   ├── crud/               
│   │   ├── __init__.py
│   │   └── producto.py      # Operaciones CRUD
│   └── routes/             
│       ├── __init__.py
│       └── productos.py     # Endpoints REST
├── tests/
│   ├── __init__.py
│   ├── conftest.py         # Configuración de tests
│   └── test_productos.py   # Tests unitarios
├── scripts/
│   └── seed_data.py        # Script de datos de prueba
├── alembic/                # Migraciones de BD
├── requirements.txt
├── Makefile               # Comandos automatizados
└── README.md
```

## 📝 Endpoints de la API

### Productos

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/apiv1/productos/` | Crear producto |
| GET | `/apiv1/productos/` | Listar todos los productos |
| GET | `/apiv1/productos/{id}` | Obtener producto por ID |
| PUT | `/apiv1/productos/{id}` | Actualizar producto |
| DELETE | `/apiv1/productos/{id}` | Eliminar producto |
| GET | `/apiv1/productos/categoria/{categoria}` | Productos por categoría |
| GET | `/apiv1/productos/disponibles/` | Solo productos disponibles |

### Otros

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/health` | Estado de la API |
| GET | `/` | Redirección a documentación |

## 🏗️ Modelo de Datos

### Producto

```json
{
  "id": 1,
  "nombre": "Pan Francés",
  "sku": "PAN-0001",
  "categoria": "Pan",
  "precio_unitario": 1.25,
  "stock": 120,
  "disponible": true,
  "fecha_registro": "2023-12-01T10:00:00Z",
  "fecha_actualizacion": "2023-12-01T10:00:00Z"
}
```

### Validaciones

- **nombre**: Obligatorio, máximo 150 caracteres
- **sku**: Único en todo el sistema, obligatorio
- **categoria**: Solo valores válidos: "Pan", "Pastelería", "Bebidas", "Otros"
- **precio_unitario**: Mayor a 0, máximo 2 decimales
- **stock**: Mayor o igual a 0
- **disponible**: Booleano, por defecto true

## 🎯 Datos de Prueba

El sistema incluye datos de prueba según especificación:

```json
[
  {
    "nombre": "Pan Francés",
    "sku": "PAN-0001",
    "categoria": "Pan",
    "precio_unitario": 1.25,
    "stock": 120
  },
  {
    "nombre": "Croissant",
    "sku": "PAS-0101",
    "categoria": "Pastelería",
    "precio_unitario": 2.75,
    "stock": 60
  }
]
```

## 🔧 Comandos Make Disponibles

```bash
make help          # Ver todos los comandos
make install       # Instalar dependencias
make dev           # Configurar entorno de desarrollo
make run           # Ejecutar servidor
make test          # Ejecutar tests
make test-cov      # Tests con cobertura
make lint          # Verificar calidad de código
make format        # Formatear código
make migrate       # Ejecutar migraciones
make seed          # Insertar datos de prueba
make clean         # Limpiar archivos temporales
make setup         # Configuración completa desde cero
```

## 🐛 Troubleshooting

### Error de conexión a PostgreSQL
```bash
# Verificar que PostgreSQL esté ejecutándose
sudo service postgresql status

# Verificar configuración en .env
cat .env
```

### Tests fallan
```bash
# Limpiar archivos temporales
make clean

# Reinstalar dependencias
make install

# Ejecutar tests
make test
```

## 🤝 Contribución

1. Fork el proyecto
2. Crear una rama feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit los cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Crear un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 👤 Autor

Desarrollado como parte del Parcial II - Curso de APIs REST con FastAPI.

---

⭐ Si este proyecto te fue útil, ¡dale una estrella!