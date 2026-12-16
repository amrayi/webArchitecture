# Web Architecture with nginx

![CI](https://github.com/amrayi/webArchitecture/actions/workflows/ci.yml/badge.svg)

A hands-on project that grows an nginx setup step by step, from a static site to a load-balanced, cached, rate-limited HTTPS reverse proxy.

```
                                   ┌─> backend1
client ──HTTPS──> nginx (:8443) ───┼─> backend2
          (:8080 redirects)        └─> backend3
```

## Features

- Static site with a custom 404 page, clean URLs and redirects
- Reverse proxy to a small Python backend (standard library only)
- Round-robin load balancing across three backends (weights and backup servers were explored along the way)
- gzip compression and proxy caching with stale responses on backend errors
- Rate limiting: 5 requests/second, burst of 10, `429` on excess
- HTTPS with a locally trusted certificate, HTTP to HTTPS redirect, security headers
- JSON access logs, `stub_status` and a report script
- Docker Compose setup

## Project structure

```
.
├── backend/app.py            # demo backend
├── certs/                    # local certificates (not committed)
├── conf/
│   ├── mysite.conf           # config for a native nginx install
│   └── security-headers.conf
├── docker/default.conf       # config used by Docker Compose
├── scripts/                  # start/stop backends, report
├── site/                     # static files
└── compose.yaml
```

## Quick start (Docker)

Requirements: Docker with Compose, and [mkcert](https://github.com/FiloSottile/mkcert).

```bash
# 1. Create a local certificate (once)
sudo apt install mkcert libnss3-tools
mkcert -install
mkdir -p certs
mkcert -cert-file certs/localhost.pem -key-file certs/localhost-key.pem localhost 127.0.0.1

# 2. Run
docker compose up -d
curl https://localhost:8443/api/

# 3. Stop
docker compose down
```

Then open https://localhost:8443 in your browser.

## Running with a native nginx (Ubuntu)

`conf/mysite.conf` uses absolute paths. Replace `/home/amrayi/Desktop/project/nginx/webArchitecture` with your own project path, and create the certificate as shown above. nginx (`www-data`) must be able to reach the project directory.

```bash
./scripts/start-backends.sh
sudo ln -s "$PWD/conf/mysite.conf" /etc/nginx/sites-enabled/mysite.conf
sudo nginx -t && sudo systemctl reload nginx
```

Monitoring (native setup only):

```bash
sudo ./scripts/report.sh
sudo tail -f /var/log/nginx/project_access.log
```

## Try it out

```bash
# HTTP to HTTPS redirect
curl -I http://localhost:8080/about

# Cache status: MISS or EXPIRED first, then HIT
for i in {1..5}; do curl -s -D - -o /dev/null https://localhost:8443/api/ | grep -i x-cache-status; done

# Rate limiting: 200s followed by 429s
for i in {1..30}; do curl -s -o /dev/null -w "%{http_code} " https://localhost:8443/api/; done; echo

# Compression
curl -s -D - -o /dev/null -H "Accept-Encoding: gzip" https://localhost:8443/api/ | grep -i content-encoding
```

## Learning path

1. Static site
2. Custom 404, `location` blocks, redirects
3. Reverse proxy
4. Load balancing and failover
5. gzip, caching, rate limiting
6. HTTPS and security headers
7. Logging and monitoring
8. Docker Compose

## Maintenance note

`docker/default.conf` is generated from `conf/mysite.conf`. After editing the latter, regenerate it (adjust the project path if yours differs):

```bash
sed -e 's#/home/amrayi/Desktop/project/nginx/webArchitecture#/project#g' \
    -e 's#127.0.0.1:500\([123]\)#backend\1:5000#' \
    -e 's#/var/log/nginx/project_access.log#/dev/stdout#' \
    -e 's#/var/log/nginx/project_error.log#/dev/stderr#' \
    -e 's#listen 127.0.0.1:8081;#listen 8081;#' \
    conf/mysite.conf > docker/default.conf
```

> This is a learning project and is not hardened for production use.
## Monitoring

```bash
docker compose -f compose.yaml -f compose.monitoring.yaml up -d
```

- Grafana: http://localhost:3000 (admin / admin), dashboard "nginx overview"
- Prometheus: http://localhost:9090

![Grafana dashboard](docs/grafana.png)
