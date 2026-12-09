# Sprint 1: Foundation and Admin Management

**Duration:** 2 weeks
**Goal:** A super admin can log in, onboard gyms, assign gym admins, and set up each gym's vending machine and product catalogue. A gym admin can log in and view their own gym.

---

## Roles

| Role | Access in Sprint 1 | Access in Sprint 2 |
|---|---|---|
| `super_admin` | Full control: users, gyms, machine setup, products | Order and payment management, Razorpay management |
| `gym_admin` | Login, own profile, read-only view of own gym | View sales of own gym only |

A gym admin cannot create, edit or suspend products, and cannot change gym or machine settings.

---

## Scope

| Module | Tables Covered | In Sprint 1 |
|---|---|---|
| Authentication and Users | `users` | Yes |
| Gyms and Machine Setup | `gyms` | Yes |
| Products | `products` | Yes (super admin only) |
| Orders, Payments and Sales | `orders`, `order_items` | No (Sprint 2) |

---

## Epics and Tasks

### Epic 1: Project Setup and Database

| ID | Task | Points |
|---|---|---|
| S1-01 | Set up project structure, environments (dev) and configuration management | 3 |
| S1-02 | Apply all five migrations and verify upgrade and downgrade on a clean database | 2 |
| S1-03 | Create a seed script for the first `super_admin` account | 2 |
| S1-04 | Standardise API response and error format, add health-check endpoint | 2 |
| S1-05 | Set up CI pipeline (lint, tests, migration check) | 3 |

**Acceptance criteria**
- A fresh database reaches the latest revision with a single command.
- The downgrade path works back to base without errors.
- The seed script is safe to run more than once.

---

### Epic 2: Authentication and Users

| ID | Task | Points |
|---|---|---|
| S1-06 | Password hashing utility | 1 |
| S1-07 | Login endpoint with token issuance and refresh | 3 |
| S1-08 | Role-based access control for `super_admin` and `gym_admin` | 3 |
| S1-09 | Block login for users with `is_suspended = true` | 1 |
| S1-10 | Create gym admin (super admin only), linked to a `gym_id` | 2 |
| S1-11 | List, view, update and suspend or unsuspend users (super admin only) | 3 |
| S1-12 | Change password and "get my profile" endpoints | 2 |

**Acceptance criteria**
- Passwords are never stored or returned in plain text.
- A suspended user cannot log in, and existing tokens stop working.
- A `gym_admin` must have a valid `gym_id`. The API rejects the request otherwise, because the database allows `NULL`.
- A `gym_admin` can only see their own profile and their own gym.
- Only `super_admin` can manage other users.
- Email is unique, and duplicates return a clear error.

---

### Epic 3: Gym and Vending Machine Setup

| ID | Task | Points |
|---|---|---|
| S1-14 | Create gym (name, location, mobile number) with  `machine_code` and `machine_token` (super admin only) | 3 |
| S1-15 | Get gym by `uuid` (super admin: any gym, gym admin: own gym, read-only) | 1 |
| S1-16 | Update gym details (super admin only) | 1 |
| S1-17 | Suspend or unsuspend a gym (super admin only) | 1 |
| S1-18 | Regenerate `machine_token` for a gym (super admin only) | 2 |
| S1-19 | Machine authentication check using `machine_code` and `machine_token` | 3 |

**Acceptance criteria**
- Only `super_admin` can create, update, suspend and regenerate tokens.
- `machine_code` and `machine_token` are unique, and the token is shown in full only once at creation or regeneration.
- A suspended gym's machine is rejected at authentication.
- A gym admin can view their own gym but cannot see the machine token or edit any field.
- APIs use `uuid` as the public identifier, not the integer `id`.

---

### Epic 4: Product Management (Super Admin Only)

| ID | Task | Points |
|---|---|---|
| S1-20 | Create product (name, code, price, GST percentage) for a selected gym | 3 |
| S1-21 | Product image upload with type and size validation | 3 |
| S1-22 | search and filters (including filter by gym) | 2 |
| S1-23 | Get product by `name` | 1 |
| S1-24 | Update product details and replace image | 2 |
| S1-25 | Suspend or unsuspend a product | 1 |
| S1-26 | Machine-facing endpoint: list active products for the authenticated machine's gym | 2 |

**Acceptance criteria**
- Only `super_admin` can create, view, update or suspend products through the admin APIs. A `gym_admin` receives a permission error.
- `code` is unique within a gym, and the same code can exist in different gyms.
- `gst_percentage` must be between 0 and 100, and `price` must be non-negative.
- The machine-facing endpoint is authenticated with `machine_code` and `machine_token`, and returns only that gym's active products.
- Suspended products are excluded from the machine-facing list.
- Products are never hard-deleted, because order items will reference them. Suspend them instead.
- Uploaded images are served through a stable URL, and the stored path is saved in `image`.

---

### Epic 5: Quality and Release

| ID | Task | Points |
|---|---|---|
| S1-27 | Unit and integration tests for auth, gyms and products | 5 |
| S1-28 | Permission tests: gym admin blocked from product and gym write endpoints, cross-gym access, suspended users, wrong roles | 3 |
| S1-29 | API documentation reviewed and examples added | 2 |
| S1-30 | Deploy to staging and run a smoke test | 3 |
| S1-31 | Sprint demo and retrospective | 1 |

---

## Suggested Timeline

| Days | Focus |
|---|---|
| 1–2 | Epic 1: setup, migrations, seed, CI |
| 3–5 | Epic 2: authentication and users |
| 6–7 | Epic 3: gym and machine setup |
| 8–9 | Epic 4: products and image upload |
| 10 | Epic 5: tests, staging deploy, demo, retro |

Total estimate: about 68 points. Adjust to your team's velocity and move lower-priority items (S1-18, S1-29) to Sprint 2 if needed.

---

## Dependencies

- Users require gyms for the `gym_id` link, so build the gym model before gym admin creation (S1-10 depends on S1-13).
- Products require gyms (S1-20 depends on S1-13).
- The machine endpoint (S1-26) depends on S1-19 and S1-20.

## Risks and Open Questions

| Risk or Question | Mitigation |
|---|---|
| `users.gym_id` is nullable, so a `gym_admin` could be saved without a gym | Enforce in the API, or add a check constraint in a later migration |
| `machine_token` is stored in a unique column | Decide whether to store it hashed, which affects how it is shown after creation |
| Product image rules are undecided | Fix allowed formats and maximum size before S1-21 |
| Razorpay is managed by the super admin, but the schema has no place for Razorpay credentials | Decide whether credentials are global (configuration) or per gym (new columns or table) before Sprint 2 |
| Should a gym admin see the product list read-only? | Currently not included. Confirm with the team |
| GST rules (inclusive or exclusive price) are undecided | Confirm before Sprint 2 order totals |

---

## Definition of Done

- Code reviewed and merged to the main branch.
- Tests written and passing in CI.
- Migrations tested for both upgrade and downgrade.
- Role and permission rules verified.
- Endpoint documentation updated.
- Deployed to staging and demoed.

---

## Out of Scope (Sprint 2 Preview)

- Order creation and order items
- Payment initiation, verification and webhook handling (managed by super admin)
- Razorpay management by the super admin
- Refund handling and `paid_status` transitions
- Gym admin sales view, limited to their own gym
- Super admin sales reports across all gyms