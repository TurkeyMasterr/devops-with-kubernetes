# Log output
Generates a random UUID on startup and prints it with a timestamp to the console every 5 seconds.

## Deploy
kubectl create deployment log-output --image=turkeymasterr/log-output:1.1
kubectl logs -f deployment/log-output

