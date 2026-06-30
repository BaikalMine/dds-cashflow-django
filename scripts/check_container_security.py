from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")


compose = read("compose.yaml")
app_dockerfile = read("Dockerfile.app")
web_nginx = read("docker/web/nginx.conf")
frontend_nginx = read("docker/frontend/nginx.conf")

require("internal: true" in compose, "backend network must be marked internal")
require('ports:\n      - "8080:8080"' in compose, "only edge web service should publish host port 8080")
require("app:\n" in compose and "frontend:\n" in compose and "web:\n" in compose, "app/frontend/web services must exist")
require(compose.count("ports:") == 1, "app and frontend must not publish host ports")
require(compose.count("cap_drop:") == 3, "all services must drop Linux capabilities")
require(compose.count("no-new-privileges:true") == 3, "all services must set no-new-privileges")
require(compose.count("read_only: true") == 3, "all services must use a read-only root filesystem")
require("runserver" not in app_dockerfile, "app container must not use Django runserver")
require("gunicorn" in app_dockerfile, "app container must use Gunicorn")
require("server_tokens off;" in web_nginx, "edge nginx must hide server tokens")
require("Content-Security-Policy" in web_nginx, "edge nginx must set CSP")
require("X-Frame-Options" in web_nginx, "edge nginx must set clickjacking protection")
require("proxy_pass http://django_app;" in web_nginx, "edge nginx must proxy dynamic requests to app")
require("proxy_pass http://static_frontend;" in web_nginx, "edge nginx must proxy static requests to frontend")
require("try_files $uri =404;" in frontend_nginx, "frontend must serve only existing static files")

print("Container security configuration checks passed.")
