# BMI UMS Kubernetes Deployment

## Prerequisites

- Kubernetes cluster (v1.24+)
- kubectl configured
- Helm 3.x
- Ingress Controller (nginx)
- cert-manager (for TLS)

## Deployment Steps

### 1. Create Namespace

```bash
kubectl apply -f namespace.yaml
```

### 2. Create ConfigMap and Secrets

```bash
kubectl apply -f configmap.yaml
# Edit secret.yaml with actual values before applying
kubectl apply -f secret.yaml
```

### 3. Deploy Infrastructure

```bash
kubectl apply -f postgres.yaml
kubectl apply -f redis.yaml
```

### 4. Deploy Application

```bash
kubectl apply -f backend.yaml
kubectl apply -f frontend.yaml
kubectl apply -f celery.yaml
```

### 5. Configure Ingress

```bash
kubectl apply -f ingress.yaml
```

### 6. Configure Auto-scaling

```bash
kubectl apply -f hpa.yaml
```

## Scaling

Manual scaling:
```bash
kubectl scale deployment backend --replicas=5 -n bmi-ums
```

## Monitoring

View pods:
```bash
kubectl get pods -n bmi-ums
```

View logs:
```bash
kubectl logs -f deployment/backend -n bmi-ums
```

## Updates

Rolling update:
```bash
kubectl set image deployment/backend backend=bmi-ums-backend:v2.0 -n bmi-ums
```
