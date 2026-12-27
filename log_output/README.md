# Log output
One pod with two containers that share an emptyDir volume mounted at /shared.

- writer: generates a random UUID on startup and appends it with a timestamp to /shared/log.txt every 5 seconds
- reader: on GET /status returns the content of information.txt, the MESSAGE variable, the newest log line and the ping-pong count, which it requests over HTTP from the address in PINGPONG_URL
- settings: the ConfigMap logoutput-config provides information.txt (mounted as a file in /config) and MESSAGE (an env variable)

## Deploy
Run from the repo root. Deploy ping_pong as well, or /status returns an error.

kubectl create namespace exercises
kubectl apply -f log_output/manifests/
