Todo app: two Python HTTP servers.

- todo-app serves the page (GET /) with a random picture from Lorem Picsum, a form for new todos and the todo list. The picture is cached for 10 minutes in a persistent volume, so it survives pod restarts.
- todo-backend stores the todos in memory (GET /todos, POST /todos), so they are lost when its pod restarts. todo-app reaches it inside the cluster through TODO_BACKEND_URL.

Both listen on PORT (3000). todo-app gets all its settings from the ConfigMap todo-app-config; todo-backend gets PORT from its Deployment.

```
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/todo
kubectl create namespace project
kubectl apply -f storage/
kubectl apply -f the_project/manifests/

```
Open http://localhost:8081 (k3d cluster created with `-p 8081:80@loadbalancer`).
