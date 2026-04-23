# ServerMon

A full-stack application for **server registry management** and **real-time operational monitoring**.  
Built with Vue 3, Django 5, RabbitMQ, PostgreSQL and WebSockets.

---

## Purpose

ServerMon provides a centralised platform to:

- Manage a **server registry** (CRUD) with inline editing and real-time status updates
- Collect and display **transaction logs**, **processing logs**, **application logs**, and **exception logs**
- Monitor **processing metrics** and **telemetry** through live charts and KPI tiles
- Propagate real-time events from the backend to the UI without polling

---

## Architecture

The system follows a **Hexagonal (Ports & Adapters)** architecture with **Domain-Driven Design** principles, split across three independent services that communicate through a message broker.

```
┌─────────────────────────────────────────────────────────────────┐
│  Browser                                                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Presentation  (Vue 3 · Pinia · TailwindCSS · Port 5173) │   │
│  └──────────────────┬──────────────────────┬────────────────┘   │
│                     │ HTTP REST            │ WebSocket          │
└─────────────────────┼──────────────────────┼────────────────────┘
                      │                      │
          ┌───────────▼──────────────────────▼──────────┐
          │  API Service  (Django 5 · DRF · Channels)   │
          │  Port 8000                                  │
          │  ┌───────────────────────────────────────┐  │
          │  │  Interfaces   REST + WebSocket Hub    │  │
          │  │  Application  Commands / Queries      │  │
          │  │  Domain       Server · Monitoring     │  │
          │  │  Infra        Postgres · RabbitMQ     │  │
          │  └───────────────────────────────────────┘  │
          └─────────────────┬───────────────────────────┘
                            │
            ┌───────────────▼────────────────────────┐
            │  RabbitMQ  (Commands · Events)         │
            │  Exchange: servermon.commands (direct) │
            │  Exchange: servermon.events   (topic)  │
            └───────────────┬────────────────────────┘
                            │
          ┌─────────────────▼────────────────────────────┐
          │  Core Service  (Django worker · no HTTP)     │
          │  ┌───────────────────────────────────────┐   │
          │  │  Interfaces   Management command      │   │
          │  │  Application  CoreCommandHandler      │   │
          │  │  Domain       Processing · Services   │   │
          │  │  Infra        RabbitMQ consumer/pub   │   │
          │  └───────────────────────────────────────┘   │
          └──────────────────────────────────────────────┘

          ┌──────────────┐   ┌───────┐   ┌──────────────┐
          │  PostgreSQL  │   │ Redis │   │  RabbitMQ    │
          │  Port 5432   │   │ 6379  │   │  5672/15672  │
          └──────────────┘   └───────┘   └──────────────┘
```

### Communication patterns

| Scenario | Pattern | Transport |
|---|---|---|
| UI → CRUD mutations | HTTP → API publishes command | RabbitMQ RPC (direct reply-to) |
| UI → read queries | HTTP → API queries DB directly | PostgreSQL |
| Core → API events | Core publishes domain events | RabbitMQ topic exchange |
| API → UI push | Channel layer group broadcast | WebSocket (Django Channels) |
| Periodic telemetry | Core emits every 30 s | RabbitMQ → API → WebSocket |
| Periodic status check | Core pings all servers every 60 s | Socket probe → event |

---

## Components

### `presentation/` — Vue 3 Frontend

| Path | Role |
|---|---|
| `src/views/ServersView.vue` | Server registry page |
| `src/views/MonitorView.vue` | Monitoring dashboard |
| `src/components/servers/` | List · Row (inline edit) · Modal (add/edit) |
| `src/components/monitor/` | MetricsDashboard · MetricTile · TelemetryChart · LogViewer |
| `src/components/layout/` | Sidebar · TopBar · AppLayout |
| `src/stores/` | Pinia stores: servers · metrics · logs |
| `src/composables/useWebSocket.js` | Auto-reconnecting WebSocket client |
| `src/api/client.js` | Axios HTTP client with error handling |

**Stack:** Vue 3 · Vite · Pinia · Vue Router · TailwindCSS · Chart.js

---

### `api/` — Django API Service

```
src/
├── domain/
│   ├── server/          entities · value_objects · repositories (ABC) · events
│   └── monitoring/      entities (logs, metrics) · repositories (ABC)
├── application/
│   ├── server/          CreateServer / UpdateServer / DeleteServer commands
│   │                    GetAllServers / GetById queries · handlers
│   └── monitoring/      query handlers for all log types and metrics
├── infrastructure/
│   ├── persistence/     Django ORM models · concrete repositories · migration
│   ├── messaging/       RabbitMQPublisher · RabbitMQRPCClient · EventConsumer
│   └── websocket/       MonitorConsumer (Channels) · broadcast_sync helper
└── interfaces/
    ├── api/             DRF views · serializers · URL routes · WebSocket routing
    └── management/      run_event_consumer  management command
```

**Stack:** Django 5 · Django REST Framework · Django Channels · Daphne · Pika · Redis

---

### `core/` — Django Core Worker

```
src/
├── domain/
│   └── processing/      ProcessingContext entity · ServerStatusChecker service
├── application/
│   └── handlers.py      CoreCommandHandler  (dispatch · emit logs · emit events)
├── infrastructure/
│   ├── messaging/       RabbitMQCommandConsumer · RabbitMQEventPublisher
│   └── persistence/     ServerModel (managed=False, read-only mirror)
└── interfaces/
    └── management/      run_core_worker  management command
```

The worker runs three concurrent threads:

1. **Command consumer** — blocks on RabbitMQ, processes incoming commands
2. **Telemetry loop** — emits a `TelemetryEvent` every 30 seconds
3. **Status loop** — probes all registered servers every 60 seconds

---

### Infrastructure services

| Service | Image | Purpose |
|---|---|---|
| PostgreSQL 16 | `postgres:16-alpine` | Primary data store |
| RabbitMQ 3.13 | `rabbitmq:3.13-management-alpine` | Command & event bus |
| Redis 7 | `redis:7-alpine` | Django Channels layer |

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) ≥ 24
- [Docker Compose](https://docs.docker.com/compose/) v2 (bundled with Docker Desktop)
- *(Optional for devcontainer)* [VS Code](https://code.visualstudio.com/) + [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

---

## Running in Development

### 1. Clone / open the project

```bash
cd "Base Test"
```

### 2. Start all services

```bash
docker compose up --build
```

This will:
- Build all three service images
- Run `python manage.py migrate` before the API starts
- Start the API on **http://localhost:8000**
- Start the Frontend on **http://localhost:5173**
- Start the Core worker (no HTTP port)
- Start the API event consumer sidecar

### 3. Verify everything is up

| URL | What |
|---|---|
| http://localhost:5173 | Vue frontend |
| http://localhost:8000/api/servers/ | REST API (JSON) |
| ws://localhost:8000/ws/monitor/ | WebSocket hub |
| http://localhost:15672 | RabbitMQ Management UI (`servermon` / `servermon`) |

### 4. Useful shortcuts

```bash
# Rebuild only one service after code changes
docker compose up --build api

# Tail logs
docker compose logs -f api
docker compose logs -f core

# Run API unit + integration tests
docker compose run --rm api pytest tests/ -v

# Run Core unit tests
docker compose run --rm core pytest tests/ -v

# Open a shell inside the API container
docker compose run --rm api bash

# Run a migration manually
docker compose run --rm api python manage.py migrate
```

Or use the `Makefile` aliases:

```bash
make up          # docker compose up --build
make down        # docker compose down -v
make test-api    # pytest inside api container
make test-core   # pytest inside core container
make logs        # follow all logs
make shell-api   # bash inside api container
```

### Hot-reload in development

- **Frontend:** Vite serves with HMR — any change in `presentation/src/` reloads instantly.
- **API / Core:** The source directories are bind-mounted into the containers (`./api:/app`, `./core:/app`). Restart the container after Python changes:

```bash
docker compose restart api
docker compose restart core
```

---

## Running in Production

> Production mode disables `DEBUG`, enforces proper secrets via environment variables, and uses Daphne as the ASGI server (already the default).

### 1. Set environment variables

Create a `.env` file (or inject via your platform) for each service. Minimum required:

**`api/.env`**
```dotenv
DJANGO_SETTINGS_MODULE=config.settings.production
SECRET_KEY=<strong-random-key>
DATABASE_URL=postgresql://user:pass@postgres:5432/servermon
RABBITMQ_URL=amqp://user:pass@rabbitmq:5672/
REDIS_URL=redis://redis:6379/0
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
CORS_ALLOW_ALL_ORIGINS=False
DEBUG=False
```

**`core/.env`**
```dotenv
DJANGO_SETTINGS_MODULE=config.settings.production
SECRET_KEY=<strong-random-key>
DATABASE_URL=postgresql://user:pass@postgres:5432/servermon
RABBITMQ_URL=amqp://user:pass@rabbitmq:5672/
DEBUG=False
```

**`presentation/.env`** (build-time Vite variables)
```dotenv
VITE_API_URL=https://api.yourdomain.com
VITE_WS_URL=wss://api.yourdomain.com
```

### 2. Create `config/settings/production.py` in api/ and core/

```python
# api/config/settings/production.py
from .base import *  # noqa

DEBUG = False
CORS_ALLOW_ALL_ORIGINS = False
```

### 3. Build the frontend for static serving

```bash
docker compose run --rm presentation npm run build
# output: presentation/dist/
```

Serve `dist/` through Nginx or any static host (Netlify, S3 + CloudFront, etc.).

### 4. Start with production overrides

```bash
docker compose -f docker-compose.yml up -d
```

> For production it is recommended to place Nginx or a reverse proxy in front of the API to handle TLS termination and serve the built frontend assets.

---

## Dev Container (VS Code)

The project ships with a `.devcontainer/devcontainer.json` that gives you a fully configured Python 3.12 + Node 20 environment inside Docker, with all VS Code extensions pre-installed.

### Steps

1. Open the project folder in VS Code.
2. When prompted *"Reopen in Container"*, click it.  
   — or press `F1` → **Dev Containers: Reopen in Container**.
3. VS Code will build the images and attach to the `api` container.
4. All services (Postgres, RabbitMQ, Redis, core, presentation) start automatically via Docker Compose.

### What's pre-installed in the devcontainer

| Tool | Purpose |
|---|---|
| Python 3.12 | API / Core development |
| Node 20 | Frontend development |
| ms-python + Pylance | Python IntelliSense and type checking |
| Vue Volar | Vue 3 SFC support |
| Tailwind CSS IntelliSense | Class autocomplete |
| SQLTools + PG driver | Query PostgreSQL from VS Code |
| GitLens | Enhanced Git history |
| ms-python.debugpy | Python debugger |

### Forwarded ports inside devcontainer

| Port | Service |
|---|---|
| 8000 | Django API (Daphne) |
| 5173 | Vite dev server |
| 15672 | RabbitMQ Management |
| 5432 | PostgreSQL |

### Debugging Python (API or Core)

Add a `launch.json` entry:

```json
{
  "name": "Django API",
  "type": "debugpy",
  "request": "launch",
  "program": "${workspaceFolder}/manage.py",
  "args": ["runserver", "0.0.0.0:8000"],
  "django": true,
  "env": {
    "DJANGO_SETTINGS_MODULE": "config.settings.development"
  }
}
```

---

## Project Structure

```
Base Test/
├── .devcontainer/
│   └── devcontainer.json
├── docker-compose.yml
├── Makefile
├── presentation/          # Vue 3 frontend (port 5173)
├── api/                   # Django API + WebSocket hub (port 8000)
│   ├── src/
│   │   ├── domain/        # Entities, value objects, repository ABCs
│   │   ├── application/   # Commands, queries, handlers (CQRS)
│   │   ├── infrastructure/# ORM models, RabbitMQ, WebSocket consumers
│   │   └── interfaces/    # DRF views, URL routes, WS routing, management cmd
│   └── tests/
│       ├── unit/          # Domain + application layer tests (no DB)
│       └── integration/   # Full API tests with test DB
└── core/                  # Django command worker (no HTTP)
    ├── src/
    │   ├── domain/        # ProcessingContext, ServerStatusChecker
    │   ├── application/   # CoreCommandHandler
    │   └── infrastructure/# RabbitMQ consumer/publisher
    └── tests/
        └── unit/          # Processing domain + handler tests
```

---

## Testing

```bash
# Unit tests only (no DB, no broker)
docker compose run --rm api pytest tests/unit/ -v

# Integration tests (requires running Postgres)
docker compose run --rm api pytest tests/integration/ -v

# All tests with coverage
docker compose run --rm api pytest tests/ -v --tb=short

# Core tests
docker compose run --rm core pytest tests/ -v
```

---

## License

MIT
