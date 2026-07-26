# Stage 5: Angular Frontend Initialization

## Overview
Initialized the standalone Angular 18 application under `apps/web` with Signal-based reactive state and Tailwind CSS styling.

## Key Implementation Details
- **Auth State**: Built `AuthService` using Angular Signals (`currentUser`, `isAuthenticated`).
- **HTTP Interceptor**: Configured `authInterceptor` to attach Bearer tokens automatically to backend requests.
- **Auth Pages**: Created standalone `LoginComponent` and `RegisterComponent` with tailwind form UI.
- **Routing**: Guarded routes using `authGuard` redirecting unauthorized users to `/auth/login`.
