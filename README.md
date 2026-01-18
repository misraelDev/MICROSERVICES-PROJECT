# Microservicios con Arquitectura Hexagonal

Sistema de microservicios siguiendo **Clean Architecture** (Arquitectura Hexagonal) con FastAPI, PostgreSQL y RabbitMQ. Implementa principios SOLID, dependency inversion y comunicación event-driven.

## 🏗️ Arquitectura

```
microservices-project/
├── docker-compose.yml          # Orquestación completa
├── gateway/
│   └── nginx.conf             # API Gateway (puerto 80)
├── products/                  # Microservicio de Productos
│   └── src/
│       ├── domain/           # Lógica de negocio pura
│       ├── application/      # Casos de uso
│       ├── infrastructure/   # Adaptadores externos
│       └── interfaces/       # API REST
└── orders/                   # Microservicio de Órdenes
    └── src/
        ├── domain/           # Lógica de negocio pura
        ├── application/      # Casos de uso
        ├── infrastructure/   # Adaptadores externos
        └── interfaces/       # API REST
```

## 🚀 Inicio Rápido

### Prerrequisitos
- Docker y Docker Compose

### Ejecutar todos los servicios
```bash
# Construir e iniciar
docker-compose up --build

# En modo background
docker-compose up -d --build
```

### Verificar funcionamiento
```bash
# Health checks
curl http://localhost/health                    # API Gateway
curl http://localhost:8000/health              # Products Service
curl http://localhost:8001/health              # Orders Service

# RabbitMQ Management
# Abrir: http://localhost:15672 (guest/guest)
```

## 📊 Endpoints Disponibles

### A través del API Gateway (puerto 80)

#### Products Service
- `GET /api/v1/products` - Listar productos con paginación
- `GET /api/v1/products/{id}` - Obtener producto específico
- `POST /api/v1/products` - Crear nuevo producto
- `PATCH /api/v1/products/{id}/stock` - Actualizar stock
- `DELETE /api/v1/products/{id}` - Eliminar producto

#### Orders Service
- `GET /api/v1/orders` - Listar órdenes
- `GET /api/v1/orders/{id}` - Obtener orden específica
- `POST /api/v1/orders` - Crear nueva orden
- `PATCH /api/v1/orders/{id}/status` - Actualizar estado de orden
- `DELETE /api/v1/orders/{id}` - Cancelar orden

### Documentación Interactiva
- Products: http://localhost/docs/products
- Orders: http://localhost/docs/orders

## 🧪 Testing

### Ejecutar tests
```bash
# Products service
docker-compose exec products-service python -m pytest

# Orders service
docker-compose exec orders-service python -m pytest

# Test específico
docker-compose exec products-service python -m pytest tests/unit/test_entities.py::test_product_creation
```

## 📁 Estructura por Servicio

Cada microservicio sigue la **Arquitectura Hexagonal**:

```
service/
├── src/
│   ├── domain/           # Entidades y reglas de negocio
│   │   ├── entities.py   # Clases de dominio (Product, Order)
│   │   └── ports.py      # Interfaces/Contratos
│   ├── application/      # Casos de uso
│   │   └── use_cases.py  # Lógica de aplicación
│   ├── infrastructure/   # Adaptadores externos
│   │   ├── repository.py # PostgreSQL con asyncpg
│   │   ├── rabbitmq.py   # Mensajería asíncrona
│   │   └── products_client.py # Cliente HTTP (solo orders)
│   └── interfaces/       # Punto de entrada
│       ├── controllers.py # Endpoints FastAPI
│       └── models.py     # DTOs Pydantic
├── tests/
│   ├── unit/            # Tests de unidades
│   └── integration/     # Tests de integración
├── requirements.txt      # Dependencias Python
├── Dockerfile           # Contenedor multi-stage
└── src/main.py         # Punto de entrada
```

## 🔄 Flujo de Comunicación

1. **Cliente → API Gateway** (HTTP)
2. **API Gateway → Microservicio** (HTTP)
3. **Microservicio → Base de datos** (PostgreSQL)
4. **Microservicio → RabbitMQ** (eventos)
5. **Microservicio → Otro servicio** (HTTP sync cuando necesario)

## 🛠️ Comandos Útiles

```bash
# Ver logs
docker-compose logs -f products-service

# Ejecutar comando en contenedor
docker-compose exec products-service bash

# Detener servicios
docker-compose down

# Limpiar todo (incluyendo volúmenes)
docker-compose down -v

# Reconstruir servicio específico
docker-compose up -d --build products-service
```

## 📚 Tecnologías

- **FastAPI**: Framework web asíncrono
- **PostgreSQL**: Base de datos relacional
- **RabbitMQ**: Message broker
- **Docker**: Contenedorización
- **Nginx**: API Gateway y load balancing
- **Pydantic**: Validación de datos
- **asyncpg**: Driver PostgreSQL asíncrono

## 🎯 Principios Implementados

- **Clean Architecture**: Separación clara de responsabilidades
- **Dependency Inversion**: Interfaces en dominio, implementaciones en infraestructura
- **SOLID**: Principios de diseño orientado a objetos
- **Event-Driven**: Comunicación asíncrona vía eventos
- **Microservices**: Servicios independientes y escalables

## 👨‍💻 Desarrollo Local

### Configurar entorno
```bash
# Instalar dependencias
cd products && pip install -r requirements.txt
cd orders && pip install -r requirements.txt

# Ejecutar servicios localmente
cd products && uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
cd orders && uvicorn src.main:app --reload --host 0.0.0.0 --port 8001
```

### Ejecutar tests localmente
```bash
cd products && python -m pytest
cd orders && python -m pytest
```</content>
<parameter name="filePath">/home/misraeldev/Documentos/microservices-project/README.md