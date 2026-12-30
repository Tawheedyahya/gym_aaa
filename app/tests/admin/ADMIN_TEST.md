# Gym CRUD Tests

Tests for creating and updating gyms in the admin API.

## Positive cases

- **Create gym:** valid data returns 201 and the same name.
- **Update gym:** returns 200, the same gym is updated in the database, and the owner’s email stays the same.

## Negative cases

- **Create with a duplicate mobile or email:** returns 409.
- **Update with another gym’s mobile:** returns 409.
- **Create without name, address, mobile or email:** returns 422.

## Notes

- Every test creates its own data, so tests don’t depend on each other.
- Data is sent as form data, not JSON.
- Update does not accept email.
- Reading gyms uses GraphQL, so it isn’t covered here.