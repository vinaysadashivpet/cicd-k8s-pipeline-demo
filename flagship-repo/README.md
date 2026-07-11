# CI/CD → Kubernetes Deployment Demo

A small but complete pipeline: every push builds the app, runs tests, scans the image
for vulnerabilities, and packages it for a zero-downtime Kubernetes rollout — with
metrics visible in Grafana.

This mirrors the CI/CD rebuild I did at TransnetBW (GitLab CI/CD, Docker, Kubernetes),
rebuilt clean-room in GitHub Actions since the original pipeline code is my employer's IP.

## Architecture

```
 Push to main
      │
      ▼
 ┌─────────────┐    ┌──────────┐    ┌─────────────┐    ┌──────────────┐
 │ pytest tests│───▶│  Docker  │───▶│ Trivy scan  │───▶│ Push to GHCR │
 └─────────────┘    │  build   │    │ (HIGH/CRIT) │    └──────┬───────┘
                     └──────────┘    └─────────────┘           │
                                                                 ▼
                                                    ┌─────────────────────┐
                                                    │ helm upgrade         │
                                                    │ → Rolling Update     │
                                                    │   (zero downtime)    │
                                                    └──────────┬──────────┘
                                                                 ▼
                                                    ┌─────────────────────┐
                                                    │ Prometheus scrapes   │
                                                    │ /metrics → Grafana   │
                                                    └─────────────────────┘
```

*(Replace this ASCII block with an exported PNG from draw.io/Excalidraw once you've
drawn it properly — recruiters skim, diagrams stop the skim.)*

## What's in this repo

| Path | Purpose |
|---|---|
| `app/` | Flask API with `/health` and `/metrics` (Prometheus) endpoints |
| `Dockerfile` | Multi-stage, non-root container build |
| `.github/workflows/ci-cd.yml` | Test → build → Trivy scan → push to GHCR |
| `k8s/` | Plain Kubernetes manifests (deployment, service) |
| `helm/cicd-demo/` | Helm chart — templated version of the same deployment |
| `monitoring/` | Prometheus config + docker-compose for local Grafana/Prometheus |

## Run it locally

```bash
# 1. Run the app directly
cd app
pip install -r requirements.txt
python app.py
# → http://localhost:5000/health

# 2. Or build and run the container
docker build -t cicd-demo:local .
docker run -p 5000:5000 cicd-demo:local

# 3. Bring up monitoring
docker compose -f docker-compose.monitoring.yml up -d
# Prometheus → http://localhost:9090
# Grafana    → http://localhost:3000 (admin/admin)
```

## Deploy to Kubernetes (kind / minikube)

```bash
# Create a local cluster
kind create cluster --name cicd-demo

# Option A: plain manifests
kubectl apply -f k8s/

# Option B: Helm (recommended — this is what the CI pipeline uses)
helm install cicd-demo ./helm/cicd-demo

# Watch the rolling update in action
kubectl set image deployment/cicd-demo-cicd-demo cicd-demo=ghcr.io/YOUR-USERNAME/cicd-k8s-pipeline-demo:latest
kubectl rollout status deployment/cicd-demo-cicd-demo
```

## Why these choices

- **GitHub Actions over Jenkins/GitLab CI**: this repo lives on GitHub, so Actions
  needs zero extra infrastructure. The YAML structure (test → build → scan → push)
  is the same shape as the GitLab pipeline I rebuilt at TransnetBW.
- **Trivy before push, not after**: catching vulnerable base images before they
  reach a registry is cheaper than catching them in production.
- **Helm over raw manifests**: raw manifests are included too, for comparison —
  but Helm's templating is what scales to multiple environments (dev/staging/prod)
  without copy-pasting YAML.
- **RollingUpdate with maxUnavailable: 0**: guarantees zero-downtime deploys, at
  the cost of briefly running N+1 replicas during rollout.

## What I'd improve with more time

- Add a staging values file (`values-staging.yaml`) and a real multi-environment
  promotion flow (dev → staging → prod)
- Move image tagging from `latest` to semantic versioning + Git SHA
- Add Grafana dashboard JSON as code (currently manual setup)
- Add an ArgoCD Application manifest for GitOps-style deployment instead of
  `helm upgrade` from CI directly

## Background

Built alongside my M.Sc. thesis at Fraunhofer SIT (STRIDE threat modelling +
formal verification of a smart-home energy system) and my DevOps work at
TransnetBW and TCS. See my [profile README](https://github.com/YOUR-USERNAME) for more.
