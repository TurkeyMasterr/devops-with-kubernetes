# Log output
One pod with two containers that share an emptyDir volume mounted at /shared.

- writer: generates a random UUID on startup and appends it with a timestamp to /shared/log.txt every 5 seconds
- reader: on GET /status returns the newest log line and the ping-pong count, which it requests over HTTP from the address in PINGPONG_URL

## Deploy
Run from the repo root. Deploy ping_pong as well, or /status returns an error.

kubectl create namespace exercises
kubectl apply -f log_output/manifests/
