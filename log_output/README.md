# Log output
One pod with two containers that share an emptyDir volume mounted at /shared.

- writer: generates a random UUID on startup and appends it with a timestamp to /shared/log.txt every 5 seconds
- reader: on GET /status returns the content of information.txt, the MESSAGE variable, the newest log line and the ping-pong count, which it requests over HTTP from the address in PINGPONG_URL
- settings: the ConfigMap logoutput-config provides information.txt (mounted as a file in /config) and MESSAGE (an env variable)

## Deploy
Run from the repo root. Deploy ping_pong as well, or /status returns an error.

kubectl create namespace exercises
kubectl apply -f log_output/manifests/

## Run on AWS (exercise 3.2)
One Ingress exposes both apps: /status goes to log_output and /pingpong goes to ping_pong. The course uses GKE; I used Amazon EKS with the AWS Load Balancer Controller, which creates a load balancer from the Ingress. Both apps answer 200 on / for its health check.

Create the cluster and install the controller, then deploy both apps:

```
eksctl create cluster -f eks/cluster.yaml
helm repo add eks https://aws.github.io/eks-charts
VPC_ID=$(aws eks describe-cluster --name dwk-cluster --region eu-north-1 --query cluster.resourcesVpcConfig.vpcId --output text)
helm install aws-load-balancer-controller eks/aws-load-balancer-controller -n kube-system --version 3.6.3 --set clusterName=dwk-cluster --set serviceAccount.create=false --set serviceAccount.name=aws-load-balancer-controller --set region=eu-north-1 --set vpcId=$VPC_ID
kubectl get ingress -n exercises
```

Result: [screenshot](eks-ingress.png)

Delete the Ingress first, while the controller is still running, so it can remove the load balancer:

```
kubectl delete ingress logoutputpingpong-ingress -n exercises
kubectl delete statefulset postgres-ss -n exercises
kubectl delete pvc --all -n exercises
eksctl delete cluster -f eks/cluster.yaml --wait
```
