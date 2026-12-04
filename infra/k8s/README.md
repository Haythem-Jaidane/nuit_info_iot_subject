# Kubernetes deployment

The manifests deploy the Next.js frontend, FastAPI backend, MCP server, Mosquitto, and PostgreSQL into the `universe-twin` namespace. PostgreSQL and Mosquitto use persistent volume claims. The backend remains a single replica because events, telemetry, positions, and WebSocket clients are held in process memory; people and chat/session records are stored in PostgreSQL.

## Build images

Build images with the local tags referenced by the Deployments:

```bash
docker build -t universe-twin-backend:local ./backend
docker build -t universe-twin-frontend:local ./frontend
docker build -t universe-twin-mcp:local ./mcp_service
```

For Minikube, run those builds with `eval "$(minikube docker-env)"` in the same shell. For kind, load each image with `kind load docker-image <image> --name <cluster>`. For a remote cluster, push the images to a registry and update the image names in the manifests.

The frontend image uses same-origin `/api` requests and opens its WebSocket on the current host. The Ingress sends `/api`, `/ws`, `/health`, and API docs to the backend and the remaining paths to the frontend.

For port-forward-only access without Ingress, build the frontend with API endpoints exposed by the backend port-forward:

```bash
docker build \
  --build-arg NEXT_PUBLIC_API_URL=http://localhost:8000 \
  --build-arg NEXT_PUBLIC_WS_URL=ws://localhost:8000 \
  -t universe-twin-frontend:local ./frontend
```

## Configure credentials and deploy

Create the namespace and database password Secret before applying the manifests. Use a strong password made of URL-safe characters because the backend builds its SQLAlchemy URL from this value:

```bash
kubectl apply -f infra/k8s/namespace.yaml
kubectl -n universe-twin create secret generic database-credentials \
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 24)"
```

Add provider credentials to a Secret when chat, event generation, or feed scraping needs them. Keep these values in a secret manager for shared or production clusters:

```bash
kubectl -n universe-twin create secret generic backend-provider-secrets \
  --from-literal=GEMINI_API_KEY='replace-me' \
  --from-literal=ANTHROPIC_API_KEY='replace-me'
```

Then deploy:

```bash
kubectl apply -k infra/k8s
kubectl -n universe-twin get pods,services,pvc,ingress
```

The cluster needs a default StorageClass for the two volume claim templates and an NGINX Ingress Controller. Point `universe-twin.local` to the ingress address (for a local cluster, add the address to `/etc/hosts`). To skip Ingress, run each port-forward command in a separate terminal:

```bash
kubectl -n universe-twin port-forward service/frontend 3000:3000
kubectl -n universe-twin port-forward service/backend 8000:8000
kubectl -n universe-twin port-forward service/mcp 8001:8001
```

With Ingress configured, open `http://universe-twin.local`; the API docs are at `/docs` and the MCP endpoint is available through port forwarding at `http://localhost:8001/mcp`.

## Storage and operations

PostgreSQL claims 8 GiB and Mosquitto claims 1 GiB. Claim deletion can delete the stored data depending on the cluster's reclaim policy, so take backups before removing persistent volumes. To reach MQTT from outside the cluster, forward the MQTT service ports with `kubectl -n universe-twin port-forward service/mqtt 1883:1883 9001:9001`.

To use another hostname or TLS, update the host in `ingress.yaml` and the matching `CORS_ORIGINS` values in `configmap.yaml`. The application API and WebSocket use the ingress host automatically.
