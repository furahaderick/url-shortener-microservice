# URL Shortener Service

A microservices-based URL shortener built with FastAPI, PostgreSQL, Redis, and Celery. This system provides URL shortening with user authentication, analytics, tier-based access control, and automated URL metadata extraction.

## Overview

This project implements a URL shortening system using a microservices architecture. It features user authentication with JWT tokens, tier-based access control (FREE, PREMIUM, ADMIN), click tracking and analytics, custom URL aliases, rate limiting, and background task processing with Celery. The service uses PostgreSQL for persistent storage, Redis for caching and Celery broker, and a separate preview service for URL metadata extraction.

## Key Features

- Shorten long URLs to 6-character alphanumeric codes
- User registration and authentication with JWT tokens
- Tier-based access control (FREE, PREMIUM, ADMIN)
- Custom URL aliases for premium users
- Click tracking with IP address, user agent, and referrer
- Analytics endpoint for premium users
- Automatic URL metadata extraction (title, description, favicon)
- Background task processing with Celery (click analytics, URL archiving)
- Automatic deduplication: identical URLs return the same short code
- URL expiration support
- Fast 307 temporary redirects to original URLs
- Health check endpoint monitoring PostgreSQL and Redis
- Rate limiting on login endpoint
- Interactive API documentation via Swagger UI
- Docker Compose setup with Redis Insight for monitoring
- Circuit breaker pattern for external service calls

## Technology Stack

| Component             | Technology                             |
| --------------------- | -------------------------------------- |
| Framework             | FastAPI 0.165.x                        |
| Language              | Python 3.12+                           |
| Database              | PostgreSQL 16                          |
| Cache & Broker        | Redis 7                                |
| Task Queue            | Celery 5.x                             |
| ORM                   | SQLAlchemy 2.x (async)                 |
| Migrations            | Alembic                                |
| ID Generation         | nanoid, UUID6                          |
| Authentication        | JWT (PyJWT)                            |
| Password Hashing      | Argon2 (pwdlib)                        |
| Rate Limiting         | fastapi-limiter                        |
| Logging               | python-json-logger                     |
| HTML Parsing          | BeautifulSoup4                         |
| HTTP Client           | httpx                                  |
| Dependency Management | Poetry                                 |
| Testing               | pytest, pytest-asyncio, testcontainers |
| Containerization      | Docker & Docker Compose                |

## Project Structure

```
.
├── services/
│   ├── url_shortener_service/     # Main URL shortening service
│   │   ├── alembic/               # Database migrations
│   │   ├── app/
│   │   │   ├── clients/           # External service clients
│   │   │   ├── core/              # Configuration, dependencies
│   │   │   ├── middleware/       # Request logging
│   │   │   ├── models/            # SQLAlchemy models
│   │   │   ├── repositories/      # Data access layer
│   │   │   ├── routes/            # API endpoints
│   │   │   ├── schemas/           # Pydantic models
│   │   │   ├── services/          # Business logic
│   │   │   └── tasks/             # Celery background tasks
│   │   ├── tests/                 # Integration tests
│   │   ├── Dockerfile             # Service Dockerfile
│   │   └── pyproject.toml         # Service dependencies
│   └── url_preview_service/       # URL metadata extraction service
│       ├── app/
│       │   ├── api/               # API routes
│       │   ├── core/              # Configuration
│       │   ├── schemas/           # Pydantic models
│       │   └── services/          # HTML fetching and parsing
│       └── pyproject.toml         # Service dependencies
├── .env.example                  # Environment variable template
├── docker-compose.yml            # Docker Compose orchestration
└── README.md                     # This file
```

## Prerequisites

- Python 3.12 or higher
- Poetry for dependency management
- Docker and Docker Compose (for containerized deployment)
- PostgreSQL 16 and Redis 7 (if running locally without Docker)

## Installation and Setup

### Local Development

1. Clone the repository and navigate to the project directory:

```bash
cd URL_Shortener
```

2. Install dependencies for each service:

```bash
cd services/url_shortener_service && poetry install
cd ../url_preview_service && poetry install
```

3. Copy the environment example file and configure it:

```bash
cp .env.example .env
```

4. Edit `.env` with your configuration (see Environment Variables section)

5. Run database migrations:

```bash
cd services/url_shortener_service
poetry run alembic upgrade head
```

### Docker Deployment

The project includes Docker Compose configuration for all services.

## Environment Variables

| Variable                    | Description                        | Default     | Required |
| --------------------------- | ---------------------------------- | ----------- | -------- |
| `APP_NAME`                  | Application name                   | -           | Yes      |
| `APP_SUMMARY`               | Application description            | -           | Yes      |
| `APP_BASE_URL`              | Base URL for API endpoints         | -           | Yes      |
| `APP_DOMAIN`                | Domain for constructing short URLs | -           | Yes      |
| `REDIS_HOST`                | Redis server host                  | `localhost` | No       |
| `REDIS_PORT`                | Redis server port                  | `6379`      | No       |
| `REDIS_DB`                  | Redis database number              | `0`         | No       |
| `CELERY_BROKER_DB`          | Celery broker Redis DB             | `1`         | No       |
| `CELERY_RESULT_BACKEND_DB`  | Celery result backend Redis DB     | `2`         | No       |
| `PG_HOST`                   | PostgreSQL server host             | -           | Yes      |
| `PG_USER`                   | PostgreSQL username                | -           | Yes      |
| `PG_PASSWORD`               | PostgreSQL password                | -           | Yes      |
| `PG_PORT`                   | PostgreSQL server port             | -           | Yes      |
| `PG_DBNAME`                 | PostgreSQL database name           | -           | Yes      |
| `JWT_SECRET_KEY`            | JWT signing secret                 | -           | Yes      |
| `JWT_ALGORITHM`             | JWT algorithm                      | `HS256`     | No       |
| `ACCESS_TOKEN_EXPIRE_DAYS`  | Access token lifetime in days      | `7`         | No       |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token lifetime in days     | `1`         | No       |
| `PREVIEW_SERVICE_URL`       | URL preview service endpoint       | -           | Yes      |

## Database Migrations

The url_shortener_service uses Alembic for database migrations.

Run migrations:

```bash
cd services/url_shortener_service
poetry run alembic upgrade head
```

Create a new migration:

```bash
poetry run alembic revision --autogenerate -m "description"
```

Rollback to previous version:

```bash
poetry run alembic downgrade -1
```

## Running the Application

### Using Docker Compose (Recommended)

Start all services (shortener, preview, PostgreSQL, Redis, Redis Insight):

```bash
docker-compose up --build
```

The URL shortener service will be available at `http://localhost:8000`.
The URL preview service will be available at `http://localhost:8001`.
Redis Insight UI will be available at `http://localhost:5540`.

### Local Development

1. Ensure PostgreSQL and Redis are running locally
2. Start the URL preview service:

```bash
cd services/url_preview_service
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

3. Start the URL shortener service:

```bash
cd services/url_shortener_service
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Start Celery worker (in a separate terminal):

```bash
cd services/url_shortener_service
poetry run celery -A app.tasks.celery_app worker --loglevel=info
```

5. Start Celery beat scheduler (optional, for scheduled tasks):

```bash
cd services/url_shortener_service
poetry run celery -A app.tasks.celery_app beat --loglevel=info
```

The API documentation will be available at `http://localhost:8000/docs`.

## How the URL Shortener Works

The URL shortening process involves these steps:

1. **User Authentication**: Users register with email/password, passwords hashed with Argon2, JWT tokens issued on login.

2. **Shortening a URL**: Authenticated user POSTs long URL, service checks for duplicates, generates 6-character code, calls preview service for metadata, stores in PostgreSQL, queues background tasks, returns short URL.

3. **Redirecting**: Client accesses short code, service logs click data, validates URL is active, returns 307 redirect to original URL.

4. **Background Processing**: Celery processes click analytics and URL archiving asynchronously using Redis as broker.

5. **Tier-Based Access**: FREE (10 URLs, no aliases), PREMIUM (unlimited, aliases, analytics), ADMIN (all privileges).

## API Documentation

### URL Shortener Service

#### Health Check

**Endpoint:** `GET /health` - Returns service status and health of PostgreSQL and Redis dependencies.

#### Authentication

- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and receive JWT tokens (rate limited: 5 req/min)
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user info (requires Bearer token)

#### URL Management

- `POST /api/v1/urls` - Create short URL (requires Bearer token, returns 200 with Idempotent-Replayed header if duplicate)
- `GET /api/v1/urls` - List user URLs (requires Bearer token)
- `GET /api/v1/urls/{short_code}` - Get URL details (requires Bearer token)
- `PUT /api/v1/urls/{short_code}` - Update URL metadata (requires Bearer token)
- `DELETE /api/v1/urls/{short_code}` - Deactivate URL (requires Bearer token)
- `GET /{short_code}` - Redirect to long URL (logs click data, returns 307)
- `GET /api/v1/urls/active` - List all active URLs (ADMIN only)
- `GET /api/v1/urls/expired` - List all expired URLs (ADMIN only)
- `GET /api/v1/urls/popular` - List URLs by click count (ADMIN only)

#### Analytics

- `GET /api/v1/analytics/{short_code}` - Get click analytics (PREMIUM tier, requires Bearer token)

### URL Preview Service

#### Health Check

**Endpoint:** `GET /health` - Returns service status.

#### Preview

- `GET /api/v1/preview?url={url}` - Fetch URL metadata (title, description, favicon) using circuit breaker pattern

## Database Structure

### Users Table

- id (UUID, primary key)
- email (String 250, unique)
- password_hash (String 100)
- is_premium (Boolean)
- tier (Enum: FREE, PREMIUM, ADMIN)

### Short URLs Table

- id (UUID, primary key)
- original_url (String 2048)
- short_code (String 6, unique)
- custom_alias (String 50, unique, nullable)
- is_active (Boolean)
- expires_at (DateTime, nullable)
- title (String 255, nullable)
- description (Text, nullable)
- favicon (String 2048, nullable)
- click_count (Integer)
- created_at (DateTime)
- owner_id (UUID, foreign key to users)

### Clicks Table

- id (BigInteger, primary key)
- clicked_at (DateTime)
- ip_address (String 45, nullable)
- city (String 50, nullable)
- country (String 50, nullable)
- user_agent (String 100)
- referrer (String 2048, nullable)
- short_url_id (UUID, foreign key to short_urls)

### Tags Table

- id (UUID, primary key)
- name (String 50, unique)

### Short URL Tags Association

Many-to-many relationship between short_urls and tags.

## Testing

The url_shortener_service uses pytest with asyncio support and testcontainers for integration testing.

Run all tests:

```bash
cd services/url_shortener_service
poetry run pytest
```

Run with coverage:

```bash
poetry run pytest --cov=app --cov-report=html
```

Run specific test file:

```bash
poetry run pytest tests/integration/test_auth.py
```

Test configuration:

- Uses testcontainers for PostgreSQL and Redis
- Alembic migrations run automatically
- Database cleaned between tests
- Async fixtures for database sessions and Redis clients

## Known Limitations and Potential Improvements

**Current Limitations:**

- Geographic location data (city, country) is stored but not populated
- No bulk URL creation or deletion
- No URL validation beyond HTTP/HTTPS scheme check
- No API key authentication (only JWT)
- No OAuth integration
- Limited to 6-character short codes
- No password reset functionality
- No email verification for registration
- Admin operations cannot be performed via API (requires direct database access)
- Celery worker and beat must be started manually in local development
- Preview service lacks persistence or caching

**Potential Improvements:**

- Implement IP geolocation for click tracking
- Add bulk operations for URL management
- Add URL reachability validation before shortening
- Implement API key authentication for external integrations
- Add OAuth providers (Google, GitHub)
- Support configurable short code lengths
- Implement password reset flow
- Add email verification for registration
- Create admin API endpoints for user management
- Add webhook notifications for click events
- Implement QR code generation for short URLs
- Add URL preview/thumbnail generation
- Implement domain whitelisting/blacklisting
- Add more granular permission system
- Implement caching for frequently accessed URLs
- Add support for URL groups or folders
- Add preview service caching with Redis
- Implement automated Celery worker scaling
- Add preview service rate limiting
