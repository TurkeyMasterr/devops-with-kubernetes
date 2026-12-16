Starts an HTTP server on the port set by the PORT environment variable (default 3000) and logs Server started in port NNNN

```
kubectl create deployment todo-app --image=turkeymasterr/todo-app:1.2
kubectl set env deployment/todo-app PORT=3001
kubectl logs deployment/todo-app
```
