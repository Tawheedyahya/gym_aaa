# Admin Module

The super admin uses this module to manage gyms and payment settings. All routes need the `super_admin` role, except the GraphQL `hello` query. REST data is sent as form data.

## REST APIs

### GET /index
Lists all gyms (`uuid`, `name`), ordered by ID.

### POST /gyms
Creates a gym and its owner.
1. Checks that mobile number, machine code and token are unique.
2. Checks the parent gym (if given) and that the email is new.
3. Hashes the password and saves both in one commit.

### PUT /gyms
Updates a gym by `uuid`, after checking duplicates and the parent gym.

### POST /payment_config/{gym_uuid}
Creates or updates payment settings (Razorpay, Curlec, HitPay, iPay88).
- A new gateway needs all its details (`webhook_secret` not needed for iPay88).
- Secrets are encrypted and never returned.
- Changing keys or secrets marks the config as unverified.

## GraphQL

| Query | Returns |
|---|---|
| hello | Test message |
| gyms | All gyms, ordered by name (super_admin) |

```graphql
query {
  gyms {
    uuid name address mobileNumber machineCode
    latitude longitude timezone isSuspended
    createdAt updatedAt
  }
}
```

## Input Fields
- **Gym:** `name`, `address`, `mobile_number` are required. `parent_gym_id`, `latitude`, `longitude`, `machine_code`, `machine_token`, `is_suspended`, `timezone` are optional.
- **Create only:** `email` (required), `password` (optional).
- **Update only:** `uuid` (required).
- **Payment:** `provider` (required), `currency`, `key_id`, `key_secret`, `webhook_secret`.

## Cache
The gym list is cached in Redis (`graphql:all_gyms`) for 120 seconds. It is cleared when a gym is created, updated or deleted through the ORM.

## Errors (REST)
| Code | Meaning |
|---|---|
| 404 | Gym or parent gym not found |
| 409 | Duplicate email or data conflict |
| 422 | Invalid input or missing payment details |
| 500 | Database error (list and create) |