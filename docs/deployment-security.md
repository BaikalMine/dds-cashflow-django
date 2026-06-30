# Deployment Security Notes

## Container Roles

- `app`: Django application server. It runs Gunicorn and migrations, stores SQLite in `/app/data`, exposes only port `8000` to Docker networks, and is connected only to the internal `backend` network.
- `frontend`: static asset server. It builds Django static files with `collectstatic`, serves `/static/` on internal port `8080`, and is connected only to the internal `backend` network.
- `web`: edge nginx. It is the only service attached to the external `edge` network and the only service publishing a host port. It proxies `/static/` to `frontend` and all other requests to `app`.

## Network Boundary

The `backend` network is declared with `internal: true`, so containers attached only to that network do not get an external route. This is the main control that keeps runtime internet access away from the Django app and frontend containers. The `web` service is intentionally attached to both networks because it is the ingress point.

## Runtime Hardening

All three services set:

- `read_only: true`
- `cap_drop: ALL`
- `security_opt: no-new-privileges:true`
- temporary writable `/tmp` through `tmpfs`

The app gets one writable named volume, `sqlite_data`, for SQLite. The frontend and web services do not require persistent writable storage.

## Django Production Settings

Production mode is controlled with environment variables:

- `DJANGO_DEBUG=0`
- `DJANGO_SECRET_KEY` must be set and must not be committed.
- `DJANGO_ALLOWED_HOSTS` must list the expected hostnames.
- `DJANGO_CSRF_TRUSTED_ORIGINS` must list the public origins used by browsers.
- `DJANGO_COOKIE_SECURE=1` and `DJANGO_SECURE_SSL_REDIRECT=1` should be enabled when TLS is active.
- `DJANGO_SECURE_HSTS_SECONDS` can be enabled after HTTPS is verified. Start with a low value before increasing it.

The app keeps Django CSRF middleware, clickjacking protection, `nosniff`, same-origin referrer policy, SameSite cookies, and HttpOnly session/CSRF cookies.

## nginx Headers

The edge nginx config sets:

- `Content-Security-Policy`
- `X-Content-Type-Options`
- `X-Frame-Options`
- `Referrer-Policy`
- `Cross-Origin-Opener-Policy`
- `Permissions-Policy`

The CSP is intentionally strict for scripts (`script-src 'self'`) and does not allow `unsafe-eval`. Inline styles are allowed because Django admin and browser-rendered form widgets may require style compatibility.
