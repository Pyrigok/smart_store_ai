# Smart Store AI

An AI-powered e-commerce backend built with **FastAPI, LangChain, LangGraph, and PostgreSQL**.

The project demonstrates the design of an AI agent capable of interacting with an e-commerce domain through tools, maintaining persistent conversation state, handling human approval workflows, and serving multiple authenticated customers with isolated data.

It also includes containerized infrastructure and an observability stack for monitoring, logging, and distributed tracing.

## Key Features

### AI Agent
- Tool-calling AI agent powered by LangChain and LangGraph.
- Stateful conversation workflows.
- Persistent conversation checkpoints stored in PostgreSQL.
- Human-in-the-loop purchase approval using LangGraph interrupts.
- Conversation streaming using Server-Sent Events (SSE).
- Conversation history and checkpoint inspection.
- Resumable interrupted agent executions.

### E-commerce Functionality
- Product information and inventory checks.
- Discount calculation.
- Shopping cart management:
  - Add products.
  - Remove products.
  - Update quantities.
  - View cart contents.
  - Clear cart.
- Customer profile retrieval.
- Purchase approval workflow.

> **Note:** The purchase workflow demonstrates an approval and execution flow. It does not integrate with a real payment provider or create external orders.

### Authentication and Security
- Customer registration and login.
- JWT-based authentication.
- Password hashing.
- Customer-specific conversation isolation.
- Customer-scoped LangGraph execution and checkpoint namespaces.
- Protected agent endpoints.

### Observability
- Structured JSON logging.
- Prometheus metrics.
- Grafana dashboards.
- Distributed tracing with OpenTelemetry and Grafana Tempo.
- Error monitoring with Sentry.
- Alert management with Prometheus Alertmanager.

## Architecture

```mermaid
flowchart TB
    Client[Client]

    subgraph Backend["FastAPI Backend"]
        Auth[Authentication API]
        Chat[Agent API]
        Health[Health API]
        Agent[LangGraph Agent]
        Tools[Agent Tools]
        Services[Application Services]
        Repositories[Repositories]
    end

    DB[(PostgreSQL)]

    subgraph Observability["Observability Stack"]
        Prometheus[Prometheus]
        Grafana[Grafana]
        Collector[OpenTelemetry Collector]
        Tempo[Grafana Tempo]
        Alertmanager[Alertmanager]
        Sentry[Sentry]
    end

    Client --> Auth
    Client --> Chat
    Client --> Health

    Chat --> Agent
    Agent --> Tools
    Tools --> Services
    Services --> Repositories
    Repositories --> DB

    Agent --> DB

    Chat --> Prometheus
    Chat --> Collector
    Collector --> Tempo
    Prometheus --> Grafana
    Prometheus --> Alertmanager
    Backend --> Sentry
    Tempo --> Grafana
```

### Agent Execution Flow

The agent uses LangGraph to orchestrate LLM calls, tool execution, and approval workflows.

```mermaid
flowchart TD
    Start([User Message]) --> LLM[LLM Node]
    LLM --> Decision{Tool call required?}

    Decision -->|Yes| Tool[Tool Node]
    Tool --> LLM

    Decision -->|No| Response[Generate Response]
    Response --> End([End])

    Tool --> Purchase{Purchase approval required?}
    Purchase -->|Yes| Interrupt[LangGraph Interrupt]
    Interrupt --> Resume[Resume with Approval]
    Resume --> Tool
```

The graph uses persistent checkpoints to preserve execution state and support conversation recovery.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.11 |
| API | FastAPI, Uvicorn |
| AI / LLM | OpenAI, LangChain, LangGraph |
| Validation | Pydantic, Pydantic Settings |
| Database | PostgreSQL 17 |
| ORM | SQLAlchemy 2 |
| Migrations | Alembic |
| Agent Persistence | LangGraph PostgreSQL Checkpointer |
| Authentication | JWT, PyJWT |
| Password Hashing | pwdlib |
| Containers | Docker, Docker Compose |
| Metrics | Prometheus |
| Dashboards | Grafana |
| Tracing | OpenTelemetry, Grafana Tempo |
| Error Monitoring | Sentry |
| Alerting | Prometheus Alertmanager |

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a customer |
| POST | `/auth/login` | Authenticate a customer |

### AI Agent

| Method | Endpoint | Description |
|---|---|---|
| POST | `/agent` | Execute an agent conversation |
| POST | `/agent/resume` | Resume an interrupted execution |
| POST | `/agent/stream` | Stream agent events using SSE |
| POST | `/agent/stream/resume` | Resume and stream an interrupted execution |
| GET | `/agent/history/{thread_id}` | Retrieve conversation history |
| GET | `/agent/thread/{thread_id}` | Retrieve thread information |
| GET | `/agent/checkpoints/{thread_id}` | Inspect conversation checkpoints |

### Health Checks

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health/live` | Liveness check |
| GET | `/health/ready` | Readiness check |

Interactive API documentation is available at:

`http://localhost:8000/docs`

## Project Structure

```text
smart_store_ai/
├── app/
│   ├── ai/
│   │   ├── nodes/
│   │   ├── graph.py
│   │   ├── async_graph.py
│   │   ├── graph_builder.py
│   │   ├── graph_state.py
│   │   ├── langchain_agent.py
│   │   ├── tools.py
│   │   └── prompts.py
│   ├── api/
│   │   ├── auth.py
│   │   ├── chat.py
│   │   └── health.py
│   ├── core/
│   │   ├── logging.py
│   │   ├── metrics.py
│   │   └── telemetry.py
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── database.py
│   ├── dependencies.py
│   ├── schemas.py
│   ├── settings.py
│   └── main.py
├── migrations/
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── prometheus.yml
├── prometheus-alerts.yml
├── otel-collector.yaml
├── tempo.yaml
└── requirements.txt
```

## Getting Started

### Prerequisites

- Docker
- Docker Compose
- OpenAI API key

### 1. Clone the repository

```bash
git clone https://github.com/Pyrigok/smart_store_ai.git
cd smart_store_ai
```

### 2. Configure environment variables

Create a local `.env` file based on the provided environment template:

```bash
cp .env.example .env
```

Configure the required values, including:

- OpenAI API key.
- PostgreSQL database name, username, and password.
- JWT secret key and token settings.
- Sentry DSN, if Sentry integration is enabled.
- Observability service ports and endpoints.

Do not commit `.env` or other files containing credentials.

### 3. Configure Alertmanager

Create a local `alertmanager.yml` using the expected Alertmanager configuration structure.

Configure notification credentials locally. Do not commit bot tokens, passwords, or other secrets.

### 4. Start the application

```bash
docker compose up --build -d
```

Docker Compose starts the infrastructure and application services.

The database health check is used to coordinate startup. The migration service runs:

```bash
alembic upgrade head
```

The API starts after the database is healthy and migrations complete successfully.

### 5. Verify the application

API health:

```bash
curl http://localhost:8000/health/live
```

Readiness:

```bash
curl http://localhost:8000/health/ready
```

API documentation:

`http://localhost:8000/docs`

### 6. Access observability tools

| Service | URL |
|---|---|
| FastAPI | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |
| Alertmanager | http://localhost:9093 |
| Grafana Tempo API | http://localhost:3200 |

Grafana is used to explore metrics and traces. Configure the appropriate data sources and dashboards as needed.

## Database Migrations

The project uses Alembic for database schema management.

To apply migrations manually:

```bash
alembic upgrade head
```

To inspect the current migration revision:

```bash
alembic current
```

## Development Goals

This project was built as a practical exploration of production-oriented Python backend and AI agent architecture, including:

- Building stateful AI agents without relying solely on simple LLM request-response patterns.
- Understanding LangChain and LangGraph orchestration.
- Implementing tool calling and human-in-the-loop workflows.
- Managing persistent state and conversation checkpoints.
- Designing authenticated, customer-isolated APIs.
- Integrating asynchronous Python workflows.
- Containerizing services and managing infrastructure with Docker Compose.
- Implementing observability through metrics, logs, traces, and alerts.

## License

No license has been added yet.
