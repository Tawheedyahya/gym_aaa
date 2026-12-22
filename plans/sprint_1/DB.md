# Gym Database

## Setup

### 1. Configure the database

Install the dependencies from `pyproject.toml`:

```bash
uv sync
```

Create a database and set the connection URL (in `.env` or `alembic.ini`):

```env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/gym_db
```

On PostgreSQL versions below 13, enable `pgcrypto` first (it provides `gen_random_uuid()`):

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;
```

### 2. Run migrations

```bash
uv run alembic upgrade head
```

## Alembic Cheatsheet

| Command | Description |
|---|---|
| `uv run alembic upgrade head` | Apply all migrations |
| `uv run alembic downgrade -1` | Roll back the last migration |
| `uv run alembic downgrade base` | Roll back everything |
| `uv run alembic current` | Show current revision |
| `uv run alembic history` | Show migration history |
| `uv run alembic revision -m "message"` | Create a new migration |

## Database Schema

### Entity Relationship

```
gyms 1 ──< users   (users.gym_id, nullable)
roles              (standalone, no foreign keys yet)
```

### Tables

#### `users`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| email | varchar(255) | unique, required |
| password | varchar(255) | required, intended for the hashed password |
| role | enum `user_role` | `super_admin` / `gym_admin` / `user` (default `gym_admin`) |
| is_suspended | boolean | required, default `false` |
| created_at | timestamptz | required, default `now()` |
| gym_id | integer | FK → `gyms.id` (nullable, `RESTRICT`), indexed |

#### `roles`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| uuid | uuid | required, unique, default `gen_random_uuid()` |
| name | varchar(100) | required, unique |
| created_at | timestamptz | required, default `now()` |

#### `gyms`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| uuid | uuid | required, unique, default `gen_random_uuid()` |
| name | varchar(150) | required |
| location | varchar(255) | required |
| mobile_number | varchar(15) | required |
| machine_code | varchar(50) | required, unique |
| machine_token | varchar(255) | required, unique |
| is_suspended | boolean | required, default `false` |
| created_at | timestamptz | required, default `now()` |
| timezone | varchar(50) | required, default `Asia/Kolkata` |

## Migration History

| Order | Revision | Description |
|---|---|---|
| 1 | `ce5d04cf390a` | Create `users` table |
| 2 | `b723d115a56f` | Create `roles` table |
| 3 | `752e50a0f893` | Create `gyms` table |
| 4 | `45a952e32a88` | Add `timezone` to `gyms` |
| 5 | `d54a40762ad2` | Add `gym_id` to `users` |