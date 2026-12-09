### 1. Configure the database

Create a database and set the connection URL (in `.env` or `alembic.ini`):

```env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/gym_db
```

On PostgreSQL versions below 13, enable the extension first:

```sql
CREATE EXTENSION IF NOT EXISTS "psycopg[binary]";
```

### 2. Run migrations

```bash
alembic upgrade head
```

## Alembic Cheatsheet

| Command | Description |
|---|---|
| `alembic upgrade head` | Apply all migrations |
| `alembic downgrade -1` | Roll back the last migration |
| `alembic downgrade base` | Roll back everything |
| `alembic current` | Show current revision |
| `alembic history` | Show migration history |
| `alembic revision -m "message"` | Create a new migration |

## Database Schema

### Entity Relationship

```
gyms 1 ──< users          (users.gym_id, nullable)
gyms 1 ──< products       (products.gym_id)
gyms 1 ──< orders         (orders.gym_id)
orders 1 ──< order_items  (order_items.order_id)
products 1 ──< order_items (order_items.product_id)
```

### Tables

#### `users`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| email | varchar(255) | unique, required |
| password | varchar(255) | hashed password |
| role | enum `user_role` | `super_admin` / `gym_admin` (default `gym_admin`) |
| is_suspended | boolean | default `false` |
| gym_id | integer | FK → `gyms.id` (nullable, `RESTRICT`), indexed |
| created_at | timestamptz | default `now()` |

#### `gyms`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| uuid | uuid | unique, default `gen_random_uuid()` |
| name | varchar(150) | |
| location | varchar(255) | |
| mobile_number | varchar(15) | |
| machine_code | varchar(50) | unique |
| machine_token | varchar(255) | unique |
| is_suspended | boolean | default `false` |
| created_at | timestamptz | default `now()` |

#### `products`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| uuid | uuid | unique |
| gym_id | integer | FK → `gyms.id` (`RESTRICT`), indexed |
| name | varchar(150) | |
| code | varchar(50) | unique per gym (`gym_id`, `code`) |
| image | varchar(255) | nullable |
| price | numeric(10,2) | |
| gst_percentage | numeric(5,2) | default `0`, check 0–100 |
| is_suspended | boolean | default `false` |
| created_at | timestamptz | default `now()` |

#### `orders`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| uuid | uuid | unique |
| gym_id | integer | FK → `gyms.id` (`RESTRICT`), indexed |
| total | numeric(10,2) | |
| paid_status | enum `payment_status` | `pending` / `paid` / `failed` / `refunded` (default `pending`) |
| razorpay_order_id | varchar(64) | unique, nullable |
| razorpay_payment_id | varchar(64) | nullable |
| razorpay_response | jsonb | raw gateway response |
| notes | text | nullable |
| paid_at | timestamptz | nullable |
| created_at | timestamptz | default `now()` |

#### `order_items`
| Column | Type | Notes |
|---|---|---|
| id | integer | PK |
| order_id | integer | FK → `orders.id` (`CASCADE`), indexed |
| product_id | integer | FK → `products.id` (`RESTRICT`), indexed |
| quantity | integer | default `1`, check `> 0` |
| price | numeric(10,2) | price snapshot at order time |
| gst_percentage | numeric(5,2) | GST snapshot at order time |
| total | numeric(10,2) | line total |

## Migration History

| Order | Revision | Description |
|---|---|---|
| 1 | `ce5d04cf390a` | Create `users` table |
| 2 | `752e50a0f893` | Create `gyms` table |
| 3 | `d54a40762ad2` | Add `gym_id` to `users` |
| 4 | `3ffaa6d17e20` | Create `products` table |
| 5 | `9ccdd6b7a0bf` | Create `orders` and `order_items` tables |

## Design Notes

- **Deletes are restricted.** Gyms, products, and users linked to a gym can't be hard-deleted while referenced. Use `is_suspended` to deactivate instead.
- **Order items snapshot `price` and `gst_percentage`**, so later product price changes don't affect past orders.
- **Public identifiers.** Use the `uuid` columns in APIs instead of auto-increment `id`s.
- **Roles.** `super_admin` manages all gyms. `gym_admin` is scoped to their `gym_id`.

## License

MIT (or your chosen license)