Todo app: two Python HTTP servers, a Postgres database and an hourly CronJob.

- todo-app serves the page (GET /) with a random picture from Lorem Picsum, a form for new todos and the todo list. The picture is cached for 10 minutes in a persistent volume, so it survives pod restarts.
- todo-backend saves the todos in Postgres (GET /todos, POST /todos). todo-app reaches it inside the cluster through TODO_BACKEND_URL.
- Postgres runs as a StatefulSet with one replica and its own volume, so the todos survive when the pods are replaced.
- todo-cronjob runs once an hour. It asks Wikipedia for a random article, sends "Read <article URL>" to todo-backend as a new todo, and exits. It gets RANDOM_URL and TODO_BACKEND_URL from its manifest and needs no database password.

Settings: todo-app uses the ConfigMap todo-app-config. todo-backend gets PGHOST, PGUSER and PGDATABASE from the ConfigMap todobackend-config, PORT from its Deployment, and the password from the Secret backenddb-secret, which is not in this repo.

The project is deployed with Kustomize: `kustomization.yaml` lists all the manifests. It runs on AWS EKS instead of GKE. The cluster is created from `eks/cluster.yaml` and needs the AWS Load Balancer Controller for the Ingress. `eks-todo.png` shows the app running there.

```
kubectl create namespace project
kubectl create secret generic backenddb-secret -n project --from-literal=db-password=<your-password>
kubectl apply -k the_project
kubectl get ingress -n project
```

Open the address shown by the last command.

To run the CronJob without waiting for the next hour:

    kubectl create job todo-test-1 --from=cronjob/todo-cronjob -n project

## Automatic deployment

Every push to any branch runs `.github/workflows/main.yaml`. It builds the three images, pushes them to Docker Hub tagged with the commit SHA, and deploys them to EKS with Kustomize.

Each branch gets its own environment. `main` is deployed to the namespace `project`, and every other branch to a namespace with the branch's name. The workflow creates the namespace and its database secret if they don't exist. The password comes from the GitHub secret `DB_PASSWORD`.

Deleting a branch runs `.github/workflows/delete.yaml`, which deletes the namespace with the branch's name and everything in it. It skips deleted tags and never deletes `project`, because that namespace belongs to `main`.

GitHub logs in to AWS with OIDC, so no AWS key is stored. The role can be used from any branch of this repo and has admin access to the cluster, because it has to create namespaces.

todo-app uses the `Recreate` strategy because its volume is ReadWriteOnce: the old pod has to release the disk before the new one starts.



## Logging and monitoring

todo-backend prints one line for every todo it receives: `todo accepted`, `todo rejected` (empty or over 140 characters) or `todo invalid` (not proper JSON), with the length and the text.

Prometheus, Loki, Alloy and Grafana run in the namespace `monitoring`. They are installed with Helm, using the values files in `monitoring/`:

```
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update
cd monitoring
helm upgrade --install prom prometheus-community/prometheus -n monitoring --create-namespace --values prom-values.yaml
helm upgrade --install loki grafana/loki -n monitoring --values loki-values.yaml
helm upgrade --install k8smon grafana/k8s-monitoring -n monitoring --values k8smon-values.yaml
helm upgrade --install grafana grafana/grafana -n monitoring --values grafana-values.yaml
kubectl port-forward -n monitoring svc/grafana 3000:80
```

Open http://localhost:3000, go to Explore, pick Loki and run:

    {namespace="project"}
