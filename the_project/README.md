Todo app: Python HTTP server. GET / serves an HTML page with a random picture from Lorem Picsum. The picture is cached for 10 minutes in a persistent volume, so it survives pod restarts. Listens on PORT (set to 3000 in the Deployment).

```
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/todo
kubectl apply -f storage/
kubectl apply -f the_project/manifests/
```
Open http://localhost:8081 (k3d cluster created with `-p 8081:80@loadbalancer`).
