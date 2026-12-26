# Ping-pong
- GET /pingpong returns "pong N" and adds 1 to the count
- GET /pings returns only the count, used by log_output inside the cluster

The count is kept in memory, so it starts again from 0 when the pod is replaced.

## Deploy
Run from the repo root:

kubectl create namespace exercises
kubectl apply -f ping_pong/manifests/
