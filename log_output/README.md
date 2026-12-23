# Log output
One pod with two containers that share an emptyDir volume mounted at /shared.

- writer: generates a random UUID on startup and appends it with a timestamp to /shared/log.txt every 5 seconds
- reader: on GET /status returns the newest log line and the ping-pong count, read from /data/pingpong.txt (persistent volume, see ping_pong/README.md)
## Deploy
kubectl apply -f manifests/
