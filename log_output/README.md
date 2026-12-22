# Log output
One pod with two containers that share an emptyDir volume mounted at /shared.

- writer: generates a random UUID on startup and appends it with a timestamp to /shared/log.txt every 5 seconds
- reader: returns the content of that file on GET /status

## Deploy
kubectl apply -f manifests/
