# Log output
One pod with two containers that share an emptyDir volume mounted at /shared.

- writer: generates a random UUID on startup and appends it with a timestamp to /shared/log.txt every 5 seconds
- reader: on GET /status returns the content of information.txt, the MESSAGE variable, the newest log line and the ping-pong count, which it requests over HTTP from the address in PINGPONG_URL
- settings: the ConfigMap logoutput-config provides information.txt (mounted as a file in /config) and MESSAGE (an env variable)

## Deploy
Run from the repo root. Deploy ping_pong as well, or /status returns an error.

kubectl create namespace exercises
kubectl apply -f log_output/manifests/

## Run on AWS (exercise 3.3)
One Gateway exposes both apps. The HTTPRoute sends /status to log_output and /pingpong to ping_pong. It replaces the Ingress from exercise 3.2. The course uses GKE; I used Amazon EKS with the AWS Load Balancer Controller, which creates a load balancer from the Gateway.

- eks/gateway-class.yaml: the GatewayClass and its AWS settings (public load balancer, traffic goes straight to the pods)
- manifests/gateway.yaml: listens for HTTP on port 80
- manifests/route.yaml: which path goes to which Service
- eks/pingpong-health.yaml: makes the load balancer check /healthz on ping-pong, so health checks don't add to the count

Create the cluster, then install the Gateway API resource types and the controller. The resource types come first because the controller only looks for them when it starts:

```
eksctl create cluster -f eks/cluster.yaml
kubectl apply --server-side=true -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.6.0/standard-install.yaml
helm repo add eks https://aws.github.io/eks-charts
VPC_ID=$(aws eks describe-cluster --name dwk-cluster --region eu-north-1 --query cluster.resourcesVpcConfig.vpcId --output text)
helm install aws-load-balancer-controller eks/aws-load-balancer-controller -n kube-system --version 3.6.3 --set clusterName=dwk-cluster --set serviceAccount.create=false --set serviceAccount.name=aws-load-balancer-controller --set region=eu-north-1 --set vpcId=$VPC_ID
kubectl create namespace exercises
kubectl apply -f eks/gateway-class.yaml -f eks/pingpong-health.yaml
```

Deploy both apps, then get the public address:

```
kubectl get gateway -n exercises
```

Result: [screenshot](eks-gateway.png)

Delete the route and the Gateway first, while the controller is still running, so it can remove the load balancer:

```
kubectl delete httproute my-route -n exercises
kubectl delete gateway my-gateway -n exercises
kubectl delete statefulset postgres-ss -n exercises
kubectl delete pvc --all -n exercises
eksctl delete cluster -f eks/cluster.yaml --wait
```

