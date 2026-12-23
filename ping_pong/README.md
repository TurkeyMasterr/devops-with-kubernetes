# Ping-pong
Returns "pong N" on GET /pingpong and saves the request count to /data/pingpong.txt.
/data is a persistent volume shared with log_output, so the count survives a pod restart.

## Deploy
Run from the repo root:

docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/kube
kubectl apply -f storage/
kubectl apply -f ping_pong/manifests/
