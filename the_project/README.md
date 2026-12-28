Todo app: two Python HTTP servers and a Postgres database.

- todo-app serves the page (GET /) with a random picture from Lorem Picsum, a form for new todos and the todo list. The picture is cached for 10 minutes in a persistent volume, so it survives pod restarts.
- todo-backend saves the todos in Postgres (GET /todos, POST /todos). todo-app reaches it inside the cluster through TODO_BACKEND_URL.
- Postgres runs as a StatefulSet with one replica and its own volume, so the todos survive when the pods are replaced.

Settings: todo-app uses the ConfigMap todo-app-config. todo-backend gets PGHOST, PGUSER and PGDATABASE from the ConfigMap todobackend-config, PORT from its Deployment, and the password from the Secret backenddb-secret, which is not in this repo.

```
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/todo
kubectl create namespace project
kubectl create secret generic backenddb-secret -n project --from-literal=db-password=<your-password>
kubectl apply -f storage/
kubectl apply -f the_project/manifests/
```

Open http://localhost:8081 (k3d cluster created with `-p 8081:80@loadbalancer`).
