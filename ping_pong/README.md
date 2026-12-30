# Ping-pong
- GET / returns "pong N" and adds 1 to the count. It is public at /pingpong, because the HTTPRoute rewrites /pingpong to /
- GET /healthz returns "ok", used by the load balancer's health check
- GET /pings returns only the count, used by log_output inside the cluster

The count is saved in a Postgres database, which runs as a StatefulSet with one replica and its own volume. It survives when the pods are replaced.

- settings: the ConfigMap pingpong-config provides PGHOST, PGUSER and PGDATABASE
- password: comes from the Secret postgres-secret, which is not in this repo

## Deploy
Run from the repo root:

kubectl create namespace exercises
kubectl create secret generic postgres-secret -n exercises --from-literal=POSTGRES_PASSWORD=<your-password>
kubectl apply -f ping_pong/manifests/

Exposed through the Gateway in log_output/manifests. For AWS, see log_output/README.md.
