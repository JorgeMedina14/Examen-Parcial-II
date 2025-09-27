# Makefile para la API REST de Panadería
# Automatiza tareas comunes de desarrollo

# Variables
PYTHON = python
PIP = pip
UVICORN = uvicorn
PYTEST = pytest
ALEMBIC = alembic

# Colores para output
GREEN = \033[0;32m
YELLOW = \033[1;33m
RED = \033[0;31m
NC = \033[0m # No Color

.PHONY: help install dev test clean run migrate seed lint format check-deps

# Target por defecto
help:
	@echo "$(GREEN)🍞 API REST Panadería - Comandos Disponibles$(NC)"
	@echo "================================================="
	@echo "$(YELLOW)Configuración:$(NC)"
	@echo "  install     - Instalar dependencias"
	@echo "  dev         - Configurar entorno de desarrollo"
	@echo ""
	@echo "$(YELLOW)Desarrollo:$(NC)"
	@echo "  run         - Ejecutar servidor de desarrollo"
	@echo "  test        - Ejecutar tests unitarios"
	@echo "  test-cov    - Ejecutar tests con cobertura"
	@echo "  lint        - Verificar calidad de código"
	@echo "  format      - Formatear código"
	@echo ""
	@echo "$(YELLOW)Base de Datos:$(NC)"
	@echo "  migrate     - Ejecutar migraciones"
	@echo "  seed        - Insertar datos de prueba"
	@echo "  db-reset    - Reiniciar base de datos"
	@echo ""
	@echo "$(YELLOW)Utilidades:$(NC)"
	@echo "  clean       - Limpiar archivos temporales"
	@echo "  check-deps  - Verificar dependencias"
	@echo "  docs        - Abrir documentación"

# Instalación de dependencias
install:
	@echo "$(GREEN)📦 Instalando dependencias...$(NC)"
	$(PIP) install -r requirements.txt

# Configuración de entorno de desarrollo
dev: install
	@echo "$(GREEN)🔧 Configurando entorno de desarrollo...$(NC)"
	$(PIP) install pytest-cov black flake8 mypy
	@echo "$(GREEN)✅ Entorno configurado correctamente$(NC)"

# Ejecutar servidor de desarrollo
run:
	@echo "$(GREEN)🚀 Iniciando servidor de desarrollo...$(NC)"
	@echo "$(YELLOW)📖 Documentación disponible en: http://localhost:8000/docs$(NC)"
	$(UVICORN) app.main:app --reload --host 0.0.0.0 --port 8000

# Ejecutar tests
test:
	@echo "$(GREEN)🧪 Ejecutando tests unitarios...$(NC)"
	$(PYTEST) tests/ -v

# Ejecutar tests con cobertura
test-cov:
	@echo "$(GREEN)🧪 Ejecutando tests con cobertura...$(NC)"
	$(PYTEST) tests/ -v --cov=app --cov-report=html --cov-report=term
	@echo "$(YELLOW)📊 Reporte de cobertura generado en htmlcov/index.html$(NC)"

# Verificar tests específicos
test-endpoints:
	@echo "$(GREEN)🧪 Ejecutando tests de endpoints...$(NC)"
	$(PYTEST) tests/test_productos.py -v

# Linting y verificación de código
lint:
	@echo "$(GREEN)🔍 Verificando calidad de código...$(NC)"
	flake8 app/ --max-line-length=100 --ignore=E501,W503
	mypy app/ --ignore-missing-imports

# Formatear código
format:
	@echo "$(GREEN)✨ Formateando código...$(NC)"
	black app/ tests/ scripts/ --line-length=100

# Migraciones de base de datos
migrate:
	@echo "$(GREEN)🗄️  Ejecutando migraciones...$(NC)"
	$(ALEMBIC) upgrade head

# Crear nueva migración
migration:
	@echo "$(GREEN)🗄️  Creando nueva migración...$(NC)"
	@read -p "Mensaje de la migración: " msg; \
	$(ALEMBIC) revision --autogenerate -m "$$msg"

# Insertar datos de prueba
seed:
	@echo "$(GREEN)🌱 Insertando datos de prueba...$(NC)"
	$(PYTHON) scripts/seed_data.py

# Reiniciar base de datos
db-reset:
	@echo "$(YELLOW)⚠️  Reiniciando base de datos...$(NC)"
	$(ALEMBIC) downgrade base
	$(ALEMBIC) upgrade head
	@echo "$(GREEN)✅ Base de datos reiniciada$(NC)"

# Limpiar archivos temporales
clean:
	@echo "$(GREEN)🧹 Limpiando archivos temporales...$(NC)"
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -f test.db
	@echo "$(GREEN)✅ Limpieza completada$(NC)"

# Verificar dependencias
check-deps:
	@echo "$(GREEN)🔍 Verificando dependencias...$(NC)"
	$(PIP) check
	@echo "$(GREEN)✅ Dependencias verificadas$(NC)"

# Abrir documentación
docs:
	@echo "$(GREEN)📖 Abriendo documentación...$(NC)"
	@echo "$(YELLOW)Asegúrate de que el servidor esté ejecutándose (make run)$(NC)"
	@echo "$(YELLOW)Documentación: http://localhost:8000/docs$(NC)"
	@if command -v start > /dev/null; then \
		start http://localhost:8000/docs; \
	elif command -v open > /dev/null; then \
		open http://localhost:8000/docs; \
	elif command -v xdg-open > /dev/null; then \
		xdg-open http://localhost:8000/docs; \
	else \
		echo "Abra manualmente: http://localhost:8000/docs"; \
	fi

# Verificar instalación
check:
	@echo "$(GREEN)✅ Verificando instalación...$(NC)"
	@$(PYTHON) --version
	@$(PIP) --version
	@echo "$(GREEN)FastAPI:$(NC) $$($(PIP) show fastapi | grep Version | cut -d' ' -f2)"
	@echo "$(GREEN)SQLAlchemy:$(NC) $$($(PIP) show sqlalchemy | grep Version | cut -d' ' -f2)"
	@echo "$(GREEN)Pytest:$(NC) $$($(PIP) show pytest | grep Version | cut -d' ' -f2)"

# Pipeline completo para CI/CD
ci: clean install test lint
	@echo "$(GREEN)🎉 Pipeline CI completado exitosamente$(NC)"

# Configuración completa desde cero
setup: dev migrate seed
	@echo "$(GREEN)🎉 Configuración completa finalizada$(NC)"
	@echo "$(YELLOW)Próximos pasos:$(NC)"
	@echo "  1. make run    - Ejecutar servidor"
	@echo "  2. make docs   - Ver documentación"
	@echo "  3. make test   - Ejecutar tests"

# Target de desarrollo rápido
quick-test: test-endpoints
	@echo "$(GREEN)⚡ Tests rápidos completados$(NC)"

# Información del proyecto
info:
	@echo "$(GREEN)🍞 API REST Panadería$(NC)"
	@echo "======================="
	@echo "$(YELLOW)Descripción:$(NC) API para gestión de productos de panadería"
	@echo "$(YELLOW)Tecnologías:$(NC) FastAPI, PostgreSQL, SQLAlchemy, Alembic"
	@echo "$(YELLOW)Puerto:$(NC) 8000"
	@echo "$(YELLOW)Documentación:$(NC) http://localhost:8000/docs"
	@echo "$(YELLOW)Health Check:$(NC) http://localhost:8000/health"