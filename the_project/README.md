Todo app: Python HTTP server, serves an HTML page on GET /. Listens on PORT (set to 3000 in the Deployment).

```
kubectl apply -f the_project/manifests/
```
Open http://localhost:8081 (k3d cluster created with `-p 8081:80@loadbalancer`).
