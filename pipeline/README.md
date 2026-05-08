# Tekton Pipeline for Flask Application

This directory contains Tekton pipeline resources to build and push the Flask application Docker image to a container registry.

## Overview

The pipeline automates the following steps:
1. Clone the Git repository containing the Flask application
2. Build the Docker image using Kaniko
3. Push the image to a container registry (Docker Hub, GCR, etc.)

## Prerequisites

### 1. Install Tekton Pipelines

Install Tekton Pipelines on your Kubernetes cluster:

```bash
kubectl apply --filename https://storage.googleapis.com/tekton-releases/pipeline/latest/release.yaml
```

Verify the installation:

```bash
kubectl get pods --namespace tekton-pipelines
```

### 2. Install Tekton CLI (tkn) - Optional but Recommended

**macOS:**
```bash
brew install tektoncd-cli
```

**Linux:**
```bash
# Download the latest release
curl -LO https://github.com/tektoncd/cli/releases/download/v0.33.0/tkn_0.33.0_Linux_x86_64.tar.gz
# Extract and install
sudo tar xvzf tkn_0.33.0_Linux_x86_64.tar.gz -C /usr/local/bin/ tkn
```

### 3. Install git-clone ClusterTask

The pipeline uses the `git-clone` ClusterTask from Tekton Hub:

```bash
kubectl apply -f https://raw.githubusercontent.com/tektoncd/catalog/main/task/git-clone/0.9/git-clone.yaml
```

## Files Description

- **pipeline.yaml**: Main Tekton Pipeline definition
- **task-build-flask-app.yaml**: Custom Task for building and pushing Docker images using Kaniko
- **pipelinerun.yaml**: Example PipelineRun to execute the pipeline
- **resources.yaml**: Supporting resources (PVC, ServiceAccount, RBAC, Secret template)

## Setup Instructions

### Step 1: Create Docker Registry Credentials

Create a Kubernetes secret with your Docker registry credentials:

**For Docker Hub:**
```bash
kubectl create secret docker-registry docker-credentials \
  --docker-server=docker.io \
  --docker-username=YOUR_DOCKERHUB_USERNAME \
  --docker-password=YOUR_DOCKERHUB_PASSWORD \
  --docker-email=YOUR_EMAIL
```

**For Google Container Registry (GCR):**
```bash
kubectl create secret docker-registry docker-credentials \
  --docker-server=gcr.io \
  --docker-username=_json_key \
  --docker-password="$(cat path/to/service-account-key.json)" \
  --docker-email=YOUR_EMAIL
```

**For Amazon ECR:**
```bash
# First, get the ECR login token
aws ecr get-login-password --region YOUR_REGION | \
kubectl create secret docker-registry docker-credentials \
  --docker-server=YOUR_ACCOUNT_ID.dkr.ecr.YOUR_REGION.amazonaws.com \
  --docker-username=AWS \
  --docker-password-stdin \
  --docker-email=YOUR_EMAIL
```

### Step 2: Apply Resources

Apply the Kubernetes resources in order:

```bash
# Apply supporting resources (PVC, ServiceAccount, RBAC)
kubectl apply -f pipeline/resources.yaml

# Apply the custom build task
kubectl apply -f pipeline/task-build-flask-app.yaml

# Apply the pipeline definition
kubectl apply -f pipeline/pipeline.yaml
```

### Step 3: Update PipelineRun Parameters

Edit `pipeline/pipelinerun.yaml` and update the following parameters:

```yaml
params:
  - name: git-url
    value: "https://github.com/YOUR_ORG/YOUR_REPO.git"  # Your Git repository
  - name: git-revision
    value: "main"  # Branch or commit SHA
  - name: image-name
    value: "demo-python-app"  # Your image name
  - name: image-tag
    value: "v1.0.0"  # Your image tag
  - name: registry
    value: "docker.io/YOUR_USERNAME"  # Your registry URL
```

### Step 4: Run the Pipeline

Execute the pipeline using one of these methods:

**Method 1: Using kubectl**
```bash
kubectl create -f pipeline/pipelinerun.yaml
```

**Method 2: Using Tekton CLI (tkn)**
```bash
tkn pipeline start flask-app-build-pipeline \
  --param git-url=https://github.com/YOUR_ORG/YOUR_REPO.git \
  --param git-revision=main \
  --param image-name=demo-python-app \
  --param image-tag=v1.0.0 \
  --param registry=docker.io/YOUR_USERNAME \
  --workspace name=shared-workspace,claimName=flask-app-pvc \
  --workspace name=docker-credentials,secret=docker-credentials \
  --serviceaccount tekton-build-sa \
  --showlog
```

## Monitoring Pipeline Execution

### View Pipeline Runs

```bash
# List all pipeline runs
kubectl get pipelineruns

# Or using tkn
tkn pipelinerun list
```

### View Pipeline Run Logs

```bash
# Using kubectl
kubectl logs -f <pipelinerun-pod-name>

# Or using tkn (recommended)
tkn pipelinerun logs flask-app-build-run -f
```

### Describe Pipeline Run

```bash
# Using kubectl
kubectl describe pipelinerun flask-app-build-run

# Or using tkn
tkn pipelinerun describe flask-app-build-run
```

## Troubleshooting

### Issue: Pipeline fails with "git-clone ClusterTask not found"

**Solution:** Install the git-clone ClusterTask:
```bash
kubectl apply -f https://raw.githubusercontent.com/tektoncd/catalog/main/task/git-clone/0.9/git-clone.yaml
```

### Issue: Authentication failure when pushing to registry

**Solution:** Verify your Docker credentials secret:
```bash
kubectl get secret docker-credentials -o yaml
kubectl describe secret docker-credentials
```

Recreate the secret if needed with correct credentials.

### Issue: PVC not bound

**Solution:** Check if your cluster has a default StorageClass:
```bash
kubectl get storageclass
```

If not, specify a StorageClass in `resources.yaml`:
```yaml
spec:
  storageClassName: standard  # or your available storage class
```

### Issue: Permission denied errors

**Solution:** Verify the ServiceAccount and RBAC are properly configured:
```bash
kubectl get serviceaccount tekton-build-sa
kubectl get role tekton-build-role
kubectl get rolebinding tekton-build-rolebinding
```

### Issue: Kaniko build fails

**Solution:** Check the Kaniko logs for specific errors:
```bash
tkn pipelinerun logs <pipelinerun-name> -t build-and-push-image
```

Common issues:
- Incorrect Dockerfile path
- Missing dependencies in Dockerfile
- Registry authentication problems

## Customization

### Using a Different Builder

If you prefer to use a different builder instead of Kaniko (e.g., Buildah), modify the `task-build-flask-app.yaml` file.

**Example with Buildah:**
```yaml
steps:
  - name: build-and-push
    image: quay.io/buildah/stable:latest
    script: |
      buildah bud -t $(params.registry)/$(params.image-name):$(params.image-tag) \
        -f $(params.dockerfile) $(workspaces.source.path)
      buildah push $(params.registry)/$(params.image-name):$(params.image-tag)
```

### Adding Tests

You can add a test task to the pipeline before building:

```yaml
tasks:
  - name: run-tests
    taskRef:
      name: pytest
    runAfter:
      - fetch-repository
    workspaces:
      - name: source
        workspace: shared-workspace
```

### Multi-Architecture Builds

To build for multiple architectures, modify the Kaniko task:

```yaml
args:
  - --dockerfile=$(params.dockerfile)
  - --context=$(workspaces.source.path)
  - --destination=$(params.registry)/$(params.image-name):$(params.image-tag)
  - --custom-platform=linux/amd64
  - --custom-platform=linux/arm64
```

## Pipeline Parameters Reference

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| git-url | Git repository URL | - | Yes |
| git-revision | Git branch, tag, or commit SHA | main | No |
| image-name | Docker image name | demo-python-app | No |
| image-tag | Docker image tag | latest | No |
| registry | Container registry URL | docker.io/your-username | Yes |

## Workspaces Reference

| Workspace | Description | Type |
|-----------|-------------|------|
| shared-workspace | Stores cloned repository and build artifacts | PVC |
| docker-credentials | Docker registry authentication | Secret |

## Clean Up

To delete all pipeline resources:

```bash
# Delete pipeline run
kubectl delete pipelinerun flask-app-build-run

# Delete pipeline and task
kubectl delete -f pipeline/pipeline.yaml
kubectl delete -f pipeline/task-build-flask-app.yaml

# Delete supporting resources
kubectl delete -f pipeline/resources.yaml
```

## Additional Resources

- [Tekton Documentation](https://tekton.dev/docs/)
- [Tekton Catalog](https://hub.tekton.dev/)
- [Kaniko Documentation](https://github.com/GoogleContainerTools/kaniko)
- [Tekton Best Practices](https://tekton.dev/docs/pipelines/pipelines/#best-practices)

## Support

For issues or questions:
1. Check the Tekton logs: `tkn pipelinerun logs <name> -f`
2. Review Kubernetes events: `kubectl get events --sort-by='.lastTimestamp'`
3. Consult the [Tekton documentation](https://tekton.dev/docs/)