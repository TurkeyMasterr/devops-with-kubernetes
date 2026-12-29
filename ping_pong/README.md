# Ping-pong
- GET /pingpong returns "pong N" and adds 1 to the count
- GET /pings returns only the count, used by log_output inside the cluster

The count is saved in a Postgres database, which runs as a StatefulSet with one replica and its own volume. It survives when the pods are replaced.

- settings: the ConfigMap pingpong-config provides PGHOST, PGUSER and PGDATABASE
- password: comes from the Secret postgres-secret, which is not in this repo

## Deploy
Run from the repo root:

kubectl create namespace exercises
kubectl create secret generic postgres-secret -n exercises --from-literal=POSTGRES_PASSWORD=<your-password>
kubectl apply -f ping_pong/manifests/

## Run on AWS (exercise 3.1)
The course uses Google Kubernetes Engine. I used Amazon EKS instead, because the Google Cloud free trial was not available to me.

The Service has type LoadBalancer, so AWS creates a public address for it. The volume uses the cluster's default storage class, so the same manifests work on k3d and EKS.

Create the cluster from the repo root, then follow the Deploy steps above:

```
eksctl create cluster -f eks/cluster.yaml
kubectl get svc pingpong-service -n exercises
```

Open `http://<EXTERNAL-IP>/pingpong`. Result: [screenshot](eks-pingpong.png)

Delete the load balancer and the volume before the cluster, so nothing paid is left:

```
kubectl delete svc pingpong-service -n exercises
kubectl delete statefulset postgres-ss -n exercises
kubectl delete pvc --all -n exercises
eksctl delete cluster -f eks/cluster.yaml --wait
```
