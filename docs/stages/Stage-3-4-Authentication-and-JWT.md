# Stage 3 & 4: Backend Authentication & Security Setup

## Overview
Implemented token-based JWT authentication, custom domain exception handlers, and database-backed password hashing.

## Key Implementation Details
- **Security**: Replaced legacy `passlib` context with direct `bcrypt` hashing for Python 3.14 compatibility.
- **JWT Handling**: Token encoding and decoding utilities (`src/core/security.py`) supporting access tokens and refresh tokens.
- **Swagger Integration**: Configured `HTTPBearer` security dependency for simple token authorization in API docs.
- **Global Error Handling**: Added custom `DomainException` middleware to handle validation errors cleanly as `400 Bad Request`.
