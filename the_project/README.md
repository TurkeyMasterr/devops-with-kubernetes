Todo app: two Python HTTP servers.

- todo-app serves the page (GET /) with a random picture from Lorem Picsum, a form for new todos and the todo list. The picture is cached for 10 minutes in a persistent volume, so it survives pod restarts.
- todo-backend stores the todos in memory (GET /todos, POST /todos), so they are lost when its pod restarts. todo-app reaches it inside the cluster through TODO_BACKEND_URL.

Both listen on PORT (set to 3000 in the Deployments).
