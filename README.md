# K3s Full-Stack Observability Lab

### End-to-End SRE Observability Implementation on AWS EC2

An end-to-end Kubernetes observability project that integrates **metrics, logs, distributed tracing, dashboards, and alert notifications** for a containerized FastAPI application running on a single-node K3s cluster hosted on AWS EC2.

This project demonstrates how an SRE/DevOps engineer can implement a complete observability stack using Prometheus, Grafana Alloy, Loki, OpenTelemetry, Tempo, Grafana, and Alertmanager, with Microsoft Teams notifications for application alerts.

The objective is not simply to install monitoring tools, but to understand how telemetry is generated, collected, processed, stored, queried, visualized, correlated, and used for alerting.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Project Objectives](#2-project-objectives)
3. [Architecture](#3-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Infrastructure and Prerequisites](#5-infrastructure-and-prerequisites)
6. [Repository Structure](#6-repository-structure)
7. [Understanding the Observability Data Flow](#7-understanding-the-observability-data-flow)
8. [AWS EC2 Environment Setup](#8-aws-ec2-environment-setup)
9. [K3s Installation and Configuration](#9-k3s-installation-and-configuration)
10. [Helm Installation and Repository Configuration](#10-helm-installation-and-repository-configuration)
11. [FastAPI Application Implementation](#11-fastapi-application-implementation)
12. [Container Image Build Using Buildah](#12-container-image-build-using-buildah)
13. [Kubernetes Application Deployment](#13-kubernetes-application-deployment)
14. [Prometheus Setup](#14-prometheus-setup)
15. [Loki Setup](#15-loki-setup)
16. [Grafana Alloy Setup](#16-grafana-alloy-setup)
17. [OpenTelemetry Collector Setup](#17-opentelemetry-collector-setup)
18. [Tempo Setup](#18-tempo-setup)
19. [Grafana Setup](#19-grafana-setup)
20. [Grafana Access Through SSH Tunneling](#20-grafana-access-through-ssh-tunneling)
21. [End-to-End Metrics Verification](#21-end-to-end-metrics-verification)
22. [End-to-End Logs Verification](#22-end-to-end-logs-verification)
23. [End-to-End Distributed Tracing Verification](#23-end-to-end-distributed-tracing-verification)
24. [Metrics, Logs, and Traces Correlation](#24-metrics-logs-and-traces-correlation)
25. [Prometheus Alerting Configuration](#25-prometheus-alerting-configuration)
26. [Microsoft Teams Notification Integration](#26-microsoft-teams-notification-integration)
27. [End-to-End Alert Testing](#27-end-to-end-alert-testing)
28. [Troubleshooting and Lessons Learned](#28-troubleshooting-and-lessons-learned)
29. [Security Considerations](#29-security-considerations)
30. [Complete Deployment Verification](#30-complete-deployment-verification)
31. [Project Limitations and Production Considerations](#31-project-limitations-and-production-considerations)
32. [Cleanup and AWS Resource Deletion](#32-cleanup-and-aws-resource-deletion)
33. [Final Project Outcome](#33-final-project-outcome)

---

# 1. Project Overview

In modern Kubernetes environments, applications are distributed across containers, pods, services, and nodes.

When an application experiences performance degradation or failures, checking application logs alone is not sufficient.

An SRE engineer needs visibility into:

- **Metrics:** What is happening with the application and infrastructure?
- **Logs:** What happened inside the application?
- **Traces:** Which operations were executed, and where did the request spend its time?
- **Alerts:** How can the team be notified when something goes wrong?

This project implements all four capabilities in a single Kubernetes environment.

A Python FastAPI application is deployed inside K3s. The application generates Prometheus metrics, structured JSON logs, and OpenTelemetry distributed traces.

The telemetry is collected and stored using dedicated observability components and visualized through Grafana.

Prometheus also evaluates application alert rules and forwards firing and resolved notifications through Alertmanager to a Microsoft Teams channel.

**Project repository:**

https://github.com/SaiKumar7596/k3s-full-stack-observability-lab

# 2. Project Objectives

The main objectives of this project are:

- Deploy a Kubernetes environment using K3s on AWS EC2.
- Containerize a Python FastAPI application.
- Implement application-level Prometheus metrics.
- Collect Kubernetes container logs using Grafana Alloy.
- Store and query logs using Loki.
- Implement distributed tracing using OpenTelemetry.
- Forward traces through the OpenTelemetry Collector.
- Store distributed traces using Grafana Tempo.
- Configure Grafana with Prometheus, Loki, and Tempo datasources.
- Understand the relationship between metrics, logs, and traces.
- Create Prometheus alerting rules.
- Configure Alertmanager to send notifications to Microsoft Teams.
- Verify the complete telemetry and alerting pipeline.

# 3. Architecture

## 3.1 High-Level Architecture

The architecture consists of a FastAPI application running inside a K3s cluster, together with the observability components deployed in a separate monitoring namespace.

```text
                         AWS EC2
                    Ubuntu Linux Server
                             |
                             |
                       K3s Cluster
                             |
             +---------------+----------------+
             |                                |
             |                                |
     observability-demo                    monitoring
             |                                |
             |                                |
       FastAPI Application              Observability Stack
             |                                |
       +-----+------+              +----------+-----------+
       |     |      |              |          |           |
       |     |      |              |          |           |
    Metrics Logs  Traces       Prometheus   Alloy       OTel SDK
       |     |      |              |          |           |
       |     |      |              |          |           |
       |     |      |              |         Loki       OTel Collector
       |     |      |              |          |           |
       |     |      |              |          |          Tempo
       |     |      |              |          |           |
       +-----+------+              +----------+-----------+
                                             |
                                           Grafana
                                             |
                                   Dashboards and Explore
                                             |
                                  Prometheus Alertmanager
                                             |
                                      Teams Workflow
                                             |
                                     Microsoft Teams
```

## 3.2 Individual Telemetry Pipelines

### Metrics Pipeline

```text
FastAPI Application
        |
        | /metrics
        |
    Prometheus
        |
        | PromQL
        |
      Grafana
```

### Logs Pipeline

```text
FastAPI Container
        |
        | stdout / stderr
        |
    Grafana Alloy
        |
        | Kubernetes Pod Log Discovery
        |
        Loki
        |
        | LogQL
        |
      Grafana
```

### Distributed Tracing Pipeline

```text
FastAPI Application
        |
        | OpenTelemetry SDK
        |
        | OTLP gRPC
        |
 OpenTelemetry Collector
        |
        | OTLP gRPC
        |
       Tempo
        |
        | Trace Query
        |
      Grafana
```

### Alerting Pipeline

```text
FastAPI Application
        |
        | Application Metrics
        |
    Prometheus
        |
        | Alert Rules
        |
   Alertmanager
        |
        | Teams Workflow Webhook
        |
  Microsoft Teams Channel
```

# 4. Technology Stack

| Technology | Purpose |
|---|---|
| AWS EC2 | Cloud infrastructure |
| Ubuntu | Operating system |
| K3s | Lightweight Kubernetes distribution |
| containerd | Container runtime |
| Buildah | Container image building |
| Helm | Kubernetes application deployment |
| Python | Application development |
| FastAPI | Demo application framework |
| Prometheus | Metrics collection and alert evaluation |
| Grafana Alloy | Kubernetes log collection |
| Loki | Log storage and querying |
| OpenTelemetry SDK | Application instrumentation |
| OpenTelemetry Collector | Telemetry reception and forwarding |
| Tempo | Distributed tracing backend |
| Grafana | Visualization and telemetry exploration |
| Alertmanager | Alert grouping and notification routing |
| Microsoft Teams Workflows | Notification integration |
| GitHub | Source code management |

# 5. Infrastructure and Prerequisites

## 5.1 AWS EC2 Configuration

The following infrastructure was used for this lab.

| Configuration | Value |
|---|---|
| Cloud Provider | AWS |
| Region | ap-southeast-2 (Sydney) |
| Instance Type | m7i-flex.large |
| vCPU | 2 |
| Memory | 8 GiB |
| Operating System | Ubuntu Server 26.04.1 LTS |
| Architecture | x86_64 |
| Root Volume | 30 GiB gp3 |
| Kubernetes | K3s |
| Container Runtime | containerd |

The instance provides sufficient resources for this single-node practice environment.

## 5.2 Security Group Configuration

Inbound rules:

| Type | Protocol | Port | Source |
|---|---|---|---|
| SSH | TCP | 22 | My IP (/32) |

Do not expose Grafana, Prometheus, Loki, Tempo, or Alertmanager publicly.

The observability services use Kubernetes ClusterIP services and are accessed through SSH tunneling.

## 5.3 Local Machine Requirements

The following are needed:

- Windows, Linux, or macOS workstation.
- SSH client.
- EC2 private key file.
- MobaXterm or another SSH client if desired.
- Web browser for Grafana.
- GitHub account for repository access.

# 6. Repository Structure

The repository is organized to separate application code, Kubernetes manifests, Helm configuration, and operational scripts.

```text
k3s-full-stack-observability-lab/
│
├── app/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── k8s/
│   ├── namespace.yaml
│   ├── deployment.yaml
│   └── service.yaml
│
├── helm/
│   ├── prometheus-values.yaml
│   ├── loki-values.yaml
│   ├── alloy-values.yaml
│   ├── tempo-values.yaml
│   ├── otel-collector-values.yaml
│   ├── grafana-values.yaml
│   └── teams-alerts-values.yaml
│
├── scripts/
│   └── generate-traffic.sh
│
├── .dockerignore
├── .gitignore
└── README.md
```

### Purpose of Each Directory

**app/**

Contains the FastAPI application, Python dependencies, and Dockerfile.

**k8s/**

Contains Kubernetes namespace, Deployment, and Service manifests.

**helm/**

Contains the custom Helm values used to configure each observability component.

**scripts/**

Contains the script used to generate application traffic for testing metrics, logs, and traces.

**.gitignore**

Prevents credentials, private keys, generated files, and other unwanted files from being committed.

**.dockerignore**

Prevents unnecessary files from being included in the container image build context.

# 7. Understanding the Observability Data Flow

Before deploying the components, it is important to understand why each tool is required.

## 7.1 Why Prometheus?

Prometheus is a metrics monitoring and alerting system.

It periodically scrapes metrics exposed by the application and stores them as time-series data.

For example:

```text
app_requests_total
app_request_duration_seconds
```

Prometheus helps answer questions such as:

- How many requests are being received?
- How many requests are failing?
- What is the application request rate?
- How long are requests taking?

Prometheus uses PromQL to query metrics.

## 7.2 Why Grafana Alloy?

Grafana Alloy is responsible for collecting application container logs.

It discovers Kubernetes pods through the Kubernetes API, reads their container logs, and forwards the logs to Loki.

The application does not need to send its logs directly to Loki.

The log collection flow is:

```text
Kubernetes Pod
      |
      |
 Container Logs
      |
      |
 Grafana Alloy
      |
      |
     Loki
```

## 7.3 Why Loki?

Loki is a log aggregation system.

It stores logs and allows users to query them using LogQL.

In this project, Loki receives logs from Alloy.

Example query:

```logql
{instance=~".*fastapi-observability.*"}
```

## 7.4 Why OpenTelemetry?

OpenTelemetry provides a standard approach for generating and exporting telemetry.

The FastAPI application is instrumented using the OpenTelemetry SDK.

The SDK creates trace information for incoming requests and custom application operations.

The traces are exported using OTLP gRPC.

## 7.5 Why OpenTelemetry Collector?

The OpenTelemetry Collector acts as an intermediate telemetry processing component.

It receives traces from the application, processes them, and forwards them to Tempo.

This separates application instrumentation from the final tracing storage backend.

## 7.6 Why Tempo?

Tempo is a distributed tracing backend.

It receives traces from the OpenTelemetry Collector and stores them for querying through Grafana.

It helps identify:

- Request execution paths.
- Individual spans.
- Operation duration.
- Parent-child relationships between spans.
- Slow operations and application bottlenecks.

## 7.7 Why Grafana?

Grafana provides a single interface for exploring all three telemetry types.

It connects to:

- Prometheus for metrics.
- Loki for logs.
- Tempo for traces.

Instead of switching between different monitoring tools, an engineer can investigate application behavior through one interface.

# 8. AWS EC2 Environment Setup

Launch an EC2 instance with the configuration described in Section 5.

During instance creation:

1. Select Ubuntu Server 26.04.1 LTS, 64-bit x86.
2. Select m7i-flex.large.
3. Configure a 30 GiB gp3 root volume.
4. Create or select an SSH key pair.
5. Configure a security group allowing SSH only from your current public IP.
6. Launch the instance.

<img width="975" height="352" alt="image" src="https://github.com/user-attachments/assets/c4b81782-529f-4b0a-a16e-0df6570dfa1d" />


<img width="975" height="202" alt="image" src="https://github.com/user-attachments/assets/3de632f6-4c29-442b-9eba-be10b45893cf" />


<img width="975" height="424" alt="image" src="https://github.com/user-attachments/assets/566667d4-4846-4703-9847-e45b50ed0a33" />


<img width="975" height="177" alt="image" src="https://github.com/user-attachments/assets/0ea27543-13bc-4dca-9309-8836963ea159" />


<img width="975" height="215" alt="image" src="https://github.com/user-attachments/assets/3eb90d78-5917-4889-94c3-4de188bcfd1a" />

<img width="975" height="463" alt="image" src="https://github.com/user-attachments/assets/949f98bf-a177-4ae3-9233-c50663cfb08d" />


## Connect through SSH

```bash
ssh -i "YOUR_KEY.pem" ubuntu@EC2_PUBLIC_IP
```

<img width="975" height="308" alt="image" src="https://github.com/user-attachments/assets/e8e794e3-3f82-4dfe-acc8-c06ef5e6979b" />


## Update the operating system

```bash
sudo apt update
sudo apt upgrade -y
```

## Install common utilities

```bash
sudo apt install -y \
  curl \
  wget \
  git \
  jq \
  unzip \
  ca-certificates \
  buildah
```

## Clone the project repository

```bash
git clone https://github.com/SaiKumar7596/k3s-full-stack-observability-lab.git

cd ~/k3s-full-stack-observability-lab
```

<img width="975" height="196" alt="image" src="https://github.com/user-attachments/assets/5c99eb86-1368-4c5a-9870-ac79df8abf35" />


<img width="975" height="147" alt="image" src="https://github.com/user-attachments/assets/d51f72f3-6f95-4031-8025-dbd023aa126b" />


Verify the project files:

```bash
ls -la
```

## Verify the system

```bash
uname -a
free -h
df -h
nproc
```

# 9. K3s Installation and Configuration

## 9.1 Why K3s?

K3s is a lightweight Kubernetes distribution.

It is suitable for this lab because it provides Kubernetes functionality with lower resource requirements than a full multi-node Kubernetes installation.

K3s uses containerd as its container runtime.

Therefore, a separate Docker daemon is not required.

## 9.2 Install K3s

Install K3s with Traefik disabled:

```bash
curl -sfL https://get.k3s.io | \
  INSTALL_K3S_EXEC="--disable=traefik" sh -
```

Traefik was disabled because this lab does not require a public ingress controller.

Verify the service:

```bash
sudo systemctl status k3s
```

<img width="975" height="381" alt="image" src="https://github.com/user-attachments/assets/2f5b583e-9108-4e5e-a63f-d14f38d938e2" />


Verify the node:

```bash
sudo kubectl get nodes -o wide
```

<img width="975" height="180" alt="image" src="https://github.com/user-attachments/assets/21069b0a-845f-4966-9881-025efce323ec" />


## 9.3 Configure kubectl

Create the kubeconfig directory:

```bash
mkdir -p ~/.kube
```

Copy the K3s configuration:

```bash
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
```

Set ownership and permissions:

```bash
sudo chown ubuntu:ubuntu ~/.kube/config

chmod 600 ~/.kube/config
```

Configure KUBECONFIG:

```bash
unset KUBECONFIG

export KUBECONFIG=$HOME/.kube/config

echo 'export KUBECONFIG=$HOME/.kube/config' >> ~/.bashrc

source ~/.bashrc
```

Verify:

```bash
kubectl get nodes

kubectl get pods -A

kubectl top nodes
```

Expected node status:

```text
NAME                 STATUS
ip-172-31-46-192     Ready
```

The K3s node should be Ready.

# 10. Helm Installation and Repository Configuration

## 10.1 Why Helm?

Helm is a Kubernetes package manager.

Instead of manually creating every Kubernetes resource for Prometheus, Loki, Grafana, and other tools, Helm installs the components using charts.

Custom configuration is maintained in the values files under the `helm/` directory.

Install Helm 3:

```bash
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
```

Verify:

```bash
helm version
```

<img width="975" height="200" alt="image" src="https://github.com/user-attachments/assets/eefb47be-881a-4948-b4bf-af69cc9a3da8" />


## 10.2 Add Helm Repositories

Add the Prometheus repository:

```bash
helm repo add prometheus-community \
  https://prometheus-community.github.io/helm-charts
```

Add the Grafana repository:

```bash
helm repo add grafana \
  https://grafana.github.io/helm-charts
```

Add the OpenTelemetry repository:

```bash
helm repo add open-telemetry \
  https://open-telemetry.github.io/opentelemetry-helm-charts
```

Update repositories:

```bash
helm repo update
```

Verify:

```bash
helm repo list
```

## 10.3 Chart Versions Used

The following chart versions were used in this implementation.

| Component | Helm Chart | Chart Version |
|---|---|---|
| Prometheus | prometheus-community/prometheus | 31.2.0 |
| Loki | grafana/loki | 7.7.0 |
| Alloy | grafana/alloy | 1.16.1 |
| Tempo | grafana/tempo | 1.24.4 |
| OpenTelemetry Collector | open-telemetry/opentelemetry-collector | 0.184.3 |
| Grafana | grafana/grafana | 10.5.15 |

Pinning chart versions makes deployments more reproducible.

# 11. FastAPI Application Implementation

## 11.1 Why FastAPI?

FastAPI is used as the sample application to generate realistic application telemetry.

It provides HTTP endpoints that allow us to simulate successful requests, application processing, and failures.

The application exposes the following endpoints:

| Endpoint | Purpose |
|---|---|
| `/` | Main application endpoint |
| `/health` | Health check |
| `/work` | Simulates application processing |
| `/error` | Intentionally returns HTTP 500 |
| `/metrics` | Exposes Prometheus metrics |

## 11.2 Application Metrics

The application uses the Prometheus Python client.

Two main metrics are exposed:

**Request Counter**

```text
app_requests_total
```

Tracks the total number of application requests.

Labels include:

- method
- endpoint
- status

**Request Duration Histogram**

```text
app_request_duration_seconds
```

Tracks application request duration.

These metrics allow Prometheus to calculate request rates and analyze application performance.

## 11.3 Structured Application Logging

The application produces structured JSON logs.

Example:

```json
{
  "timestamp": "2026-12-13 16:22:32",
  "level": "INFO",
  "logger": "observability-app",
  "message": "Health check successful",
  "trace_id": "example-trace-id",
  "span_id": "example-span-id"
}
```

The trace ID and span ID help correlate application logs with distributed traces.

The example IDs above are illustrative.

## 11.4 OpenTelemetry Instrumentation

The FastAPI application uses:

- OpenTelemetry API.
- OpenTelemetry SDK.
- OTLP gRPC exporter.
- FastAPI instrumentation.
- BatchSpanProcessor.

The application exports traces to:

```text
otel-collector.monitoring.svc.cluster.local:4317
```

The application also creates a custom span called:

```text
business-operation
```

This represents a sample business operation inside the `/work` endpoint.

## 11.5 Python Dependencies

File: `app/requirements.txt`

```text
fastapi
uvicorn[standard]
prometheus-client
opentelemetry-api
opentelemetry-sdk
opentelemetry-exporter-otlp-proto-grpc
opentelemetry-instrumentation-fastapi
```

## 11.6 Application Dockerfile

File: `app/Dockerfile`

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

RUN useradd --create-home --uid 10001 appuser

USER 10001

EXPOSE 8000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

The container runs as a non-root user.

# 12. Container Image Build Using Buildah

## 12.1 Why Buildah?

K3s uses containerd instead of Docker Engine.

For this lab, Buildah is used to build the application image without installing or running a separate Docker daemon.

## 12.2 Build the Image

Navigate to the repository:

```bash
cd ~/k3s-full-stack-observability-lab
```

Build the image:

```bash
sudo buildah bud \
  -t localhost/fastapi-observability:1.0 ./app
```

Verify:

```bash
sudo buildah images
```

## 12.3 Export the Image

Export the image into Docker archive format:

```bash
sudo buildah push \
  localhost/fastapi-observability:1.0 \
  docker-archive:/tmp/fastapi-observability.tar:localhost/fastapi-observability:1.0
```

<img width="975" height="196" alt="image" src="https://github.com/user-attachments/assets/1b2b9ac2-8b71-4faa-b5d4-27b64a245d3e" />


## 12.4 Import into K3s containerd

Import the image:

```bash
sudo k3s ctr images import /tmp/fastapi-observability.tar
```

Verify:

```bash
sudo k3s ctr images list | grep fastapi
```

<img width="975" height="296" alt="image" src="https://github.com/user-attachments/assets/eefc97ad-d9ad-4a4a-aadf-c83398f6cdb2" />


The image is now available to K3s without requiring a remote image registry.

**Important:** Because the Kubernetes Deployment uses `imagePullPolicy: Never`, this image must already exist in the node's containerd image store.

# 13. Kubernetes Application Deployment

The application is deployed in a separate namespace named:

```text
observability-demo
```

The monitoring components are deployed in:

```text
monitoring
```

This separation keeps application resources and monitoring resources logically organized.

## 13.1 Namespace Manifest

File: `k8s/namespace.yaml`

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: observability-demo
```

Apply:

```bash
kubectl apply -f k8s/namespace.yaml
```

## 13.2 Deployment Manifest

File: `k8s/deployment.yaml`

The Deployment manages the FastAPI pod.

Important configuration:

- One application replica.
- Container image: `localhost/fastapi-observability:1.0`.
- Container port: 8000.
- Image pull policy: Never.
- Resource requests and limits.
- Readiness and liveness probes.
- Prometheus scraping annotations.

The Prometheus annotations are:

```yaml
prometheus.io/scrape: "true"
prometheus.io/path: "/metrics"
prometheus.io/port: "8000"
```

These annotations allow the Prometheus Kubernetes pod discovery configuration to identify the application as a scrape target.

Apply:

```bash
kubectl apply -f k8s/deployment.yaml
```

## 13.3 Service Manifest

File: `k8s/service.yaml`

The Service provides stable internal access to the application.

Configuration:

- Service type: ClusterIP.
- Service port: 8000.
- Target port: 8000.
- Selector matches the FastAPI application pod labels.

Apply:

```bash
kubectl apply -f k8s/service.yaml
```

<img width="975" height="159" alt="image" src="https://github.com/user-attachments/assets/13ded40e-9255-4740-b21d-cf6cad96b93d" />


## 13.4 Verify Application Deployment

```bash
kubectl get pods -n observability-demo

kubectl get svc -n observability-demo

kubectl describe deployment fastapi-observability \
  -n observability-demo
```

The application pod should reach:

```text
READY   STATUS
1/1     Running
```

<img width="975" height="325" alt="image" src="https://github.com/user-attachments/assets/f2830f44-4383-4b60-a2ce-eebd167d27de" />


<img width="975" height="233" alt="image" src="https://github.com/user-attachments/assets/89eb9cef-cb7f-4e85-a586-a3b5c3882ade" />

<img width="975" height="75" alt="image" src="https://github.com/user-attachments/assets/db7c978f-1b68-4d71-9ba8-f96011af6438" />

<img width="975" height="76" alt="image" src="https://github.com/user-attachments/assets/767f6053-dd17-446d-9d55-a97f4e172b80" />

<img width="975" height="197" alt="image" src="https://github.com/user-attachments/assets/0f802bdb-a5ec-46c1-b9b2-a0ae55c26e9d" />


Check logs:

```bash
kubectl logs -n observability-demo \
  deployment/fastapi-observability --tail=20
```

# 14. Prometheus Setup

## 14.1 Purpose

Prometheus is responsible for collecting and storing application and infrastructure metrics.

It scrapes the FastAPI metrics endpoint and Kubernetes-related metrics exposed by its supporting components.

The Prometheus chart also deploys:

- Prometheus Server.
- Alertmanager.
- Kube State Metrics.
- Node Exporter.

The Pushgateway is disabled because this application exposes metrics directly for scraping.

## 14.2 Prometheus Configuration

File: `helm/prometheus-values.yaml`

Important configuration areas:

| Configuration | Purpose |
|---|---|
| alertmanager.enabled | Enables Alertmanager |
| kube-state-metrics | Collects Kubernetes object-state metrics |
| prometheus-node-exporter | Exposes node-level metrics |
| server.retention | Configures metrics retention |
| server.persistentVolume | Enables persistent storage |
| server.resources | Defines resource requests and limits |
| extraScrapeConfigs | Adds FastAPI application scraping |

The application scrape configuration is:

```yaml
extraScrapeConfigs: |
  - job_name: "fastapi-observability"
    metrics_path: /metrics
    static_configs:
      - targets:
          - "fastapi-observability.observability-demo.svc.cluster.local:8000"
```

This uses Kubernetes DNS to reach the application Service.

## 14.3 Deploy Prometheus

First create the monitoring namespace:

```bash
kubectl create namespace monitoring
```
<img width="975" height="155" alt="image" src="https://github.com/user-attachments/assets/e6817fe7-956d-4d51-a93a-c7ea0fb8295c" />


For a complete fresh installation with Teams integration, create the Teams webhook Secret first as explained in Section 26.

Then deploy Prometheus with both values files:

```bash
helm upgrade --install prometheus \
  prometheus-community/prometheus \
  --version 31.2.0 \
  -n monitoring \
  -f helm/prometheus-values.yaml \
  -f helm/teams-alerts-values.yaml \
  --wait --timeout 5m
```

The second values file adds the Teams Alertmanager configuration and application alert rule.

## 14.4 Verify Prometheus

```bash
kubectl get pods -n monitoring

kubectl get svc -n monitoring
```

Prometheus Server is available internally through:

```text
http://prometheus-server
```

Its Kubernetes Service is ClusterIP.

# 15. Loki Setup

## 15.1 Purpose

Loki is the log aggregation backend.

It stores application logs collected by Grafana Alloy.

Unlike Prometheus, which stores numerical time-series metrics, Loki is designed for log storage and querying.

## 15.2 Loki Architecture

```text
FastAPI Container
        |
        | stdout / stderr
        |
    Grafana Alloy
        |
        |
       Loki
        |
        |
      Grafana
```

## 15.3 Loki Configuration

File: `helm/loki-values.yaml`

Important settings:

| Configuration | Purpose |
|---|---|
| deploymentMode | SingleBinary deployment |
| auth_enabled | Disables authentication for this isolated lab |
| replication_factor | Set to one for single-node deployment |
| storage.type | Filesystem storage |
| schemaConfig | Configures TSDB schema |
| limits_config.retention_period | Configures log retention |
| singleBinary.replicas | Runs one Loki replica |
| persistence | Enables persistent storage |
| gateway | Disabled |
| MinIO | Disabled |

The filesystem storage configuration is appropriate for this single-node practice environment.

## 15.4 Deploy Loki

```bash
helm upgrade --install loki grafana/loki \
  --version 7.7.0 \
  -n monitoring \
  -f helm/loki-values.yaml \
  --wait --timeout 5m
```

## 15.5 Verify Loki

```bash
kubectl get pods -n monitoring

kubectl get svc loki -n monitoring

kubectl get pvc -n monitoring
```

Loki is available internally at:

```text
http://loki:3100
```

# 16. Grafana Alloy Setup

## 16.1 Purpose

Grafana Alloy collects Kubernetes container logs and forwards them to Loki.

It runs as a DaemonSet.

A DaemonSet ensures that an Alloy pod is scheduled on each eligible Kubernetes node.

Because this is a single-node cluster, one Alloy pod is sufficient.

## 16.2 How Alloy Collects Logs

Alloy uses Kubernetes service discovery to discover pods.

The configuration uses:

```alloy
discovery.kubernetes "pods" {
  role = "pod"
}
```

The discovered pod targets are passed to:

```alloy
loki.source.kubernetes "pod_logs" {
  targets    = discovery.kubernetes.pods.targets
  forward_to = [loki.write.local.receiver]
}
```

Alloy forwards logs to Loki:

```alloy
loki.write "local" {
  endpoint {
    url = "http://loki:3100/loki/api/v1/push"
  }
}
```

## 16.3 Alloy Configuration

File: `helm/alloy-values.yaml`

Important configuration:

- Controller type: DaemonSet.
- Kubernetes RBAC enabled.
- Alloy configuration stored in a ConfigMap.
- Kubernetes pod discovery enabled.
- Kubernetes pod log source enabled.
- Loki write endpoint configured.
- Resource requests and limits configured.
- Reporting disabled.

## 16.4 Deploy Alloy

```bash
helm upgrade --install alloy grafana/alloy \
  --version 1.16.1 \
  -n monitoring \
  -f helm/alloy-values.yaml \
  --wait --timeout 5m
```

## 16.5 Verify Alloy

```bash
kubectl get pods -n monitoring

kubectl logs -n monitoring \
  -l app.kubernetes.io/name=alloy \
  --all-containers --tail=30
```

Check the Alloy Service:

```bash
kubectl get svc alloy -n monitoring
```

The Alloy HTTP endpoint is available internally on port 12345.

# 17. OpenTelemetry Collector Setup

## 17.1 Purpose

The OpenTelemetry Collector receives application traces and forwards them to Tempo.

The application does not directly depend on the Tempo storage implementation.

Instead, it sends OTLP data to the Collector.

This allows the telemetry pipeline to be changed or extended without changing application instrumentation.

## 17.2 Collector Pipeline

```text
FastAPI Application
        |
        | OTLP gRPC :4317
        |
 OpenTelemetry Collector
        |
        | Memory Limiter
        |
        | Batch Processor
        |
        | OTLP Exporter
        |
       Tempo
```

## 17.3 Collector Configuration

File: `helm/otel-collector-values.yaml`

Important configuration:

**Receiver**

Receives OTLP gRPC traces on port 4317.

**Processors**

- Memory limiter.
- Batch processor.

**Exporters**

- OTLP exporter to Tempo.
- Debug exporter for observing trace export activity.

**Health Check**

The health-check extension is enabled.

The trace exporter endpoint is:

```text
tempo.monitoring.svc.cluster.local:4317
```

## 17.4 Deploy OpenTelemetry Collector

```bash
helm upgrade --install otel-collector \
  open-telemetry/opentelemetry-collector \
  --version 0.184.3 \
  -n monitoring \
  -f helm/otel-collector-values.yaml \
  --wait --timeout 5m
```

## 17.5 Verify Collector

```bash
kubectl get pods -n monitoring

kubectl get svc otel-collector -n monitoring
```

Check logs:

```bash
kubectl logs -n monitoring \
  deployment/otel-collector --tail=50
```

When the application generates traces, the Collector debug exporter can show received resource spans.

# 18. Tempo Setup

## 18.1 Purpose

Tempo stores distributed traces received from the OpenTelemetry Collector.

A trace represents an individual request or operation.

A trace can contain multiple spans representing different operations within the request.

## 18.2 Tempo Configuration

File: `helm/tempo-values.yaml`

Important configuration:

- Single-node local storage.
- OTLP gRPC receiver.
- OTLP HTTP receiver.
- Tempo query component enabled.
- Persistent volume enabled.
- Resource requests and limits.
- Trace retention configuration.

The OTLP gRPC receiver listens on port 4317.

Tempo's query interface uses port 3200.

## 18.3 Deploy Tempo

```bash
helm upgrade --install tempo grafana/tempo \
  --version 1.24.4 \
  -n monitoring \
  -f helm/tempo-values.yaml \
  --wait --timeout 5m
```

## 18.4 Verify Tempo

```bash
kubectl get pods -n monitoring

kubectl get svc tempo -n monitoring

kubectl get pvc -n monitoring
```

Tempo is available internally at:

```text
http://tempo:3200
```

Its OTLP gRPC receiver is available at:

```text
tempo.monitoring.svc.cluster.local:4317
```


<img width="975" height="258" alt="image" src="https://github.com/user-attachments/assets/4da044ef-24a8-4ea1-b6ab-f488215dd0ad" />


<img width="975" height="346" alt="image" src="https://github.com/user-attachments/assets/271453a8-fb42-40ca-897e-e5f573956c82" />


<img width="975" height="236" alt="image" src="https://github.com/user-attachments/assets/fb957af0-9ea7-4796-ac56-0b8ffb75a322" />


<img width="975" height="278" alt="image" src="https://github.com/user-attachments/assets/25d4c971-b463-4f1c-8a89-bca37e7dc966" />


<img width="975" height="335" alt="image" src="https://github.com/user-attachments/assets/55efb860-b876-4520-8910-eeac8814ef1c" />


<img width="975" height="124" alt="image" src="https://github.com/user-attachments/assets/7fcd94ed-6620-4425-840c-67392aa0e391" />



# 19. Grafana Setup

## 19.1 Purpose

Grafana provides a unified visualization and exploration interface for metrics, logs, and traces.

The project configures three datasources.

| Datasource | Backend | Purpose |
|---|---|---|
| Prometheus | Prometheus Server | Metrics |
| Loki | Loki | Logs |
| Tempo | Tempo | Distributed traces |

## 19.2 Grafana Administrator Secret

The administrator password should not be stored in the Git repository or directly in a Helm values file.

Create a Kubernetes Secret:

```bash
read -s -p "Grafana password: " GRAFANA_PASSWORD
echo

kubectl create secret generic grafana-admin \
  -n monitoring \
  --from-literal=admin-user=admin \
  --from-literal=admin-password="$GRAFANA_PASSWORD" \
  --dry-run=client -o yaml | kubectl apply -f -

unset GRAFANA_PASSWORD
```

## 19.3 Grafana Configuration

File: `helm/grafana-values.yaml`

Important configuration:

- One Grafana replica.
- ClusterIP Service.
- Persistent storage disabled for this temporary lab.
- Existing Kubernetes Secret used for administrator credentials.
- Prometheus datasource configured.
- Loki datasource configured.
- Tempo datasource configured.
- Resource requests and limits configured.

Datasource endpoints:

```text
Prometheus: http://prometheus-server
Loki:       http://loki:3100
Tempo:      http://tempo:3200
```

These endpoints use Kubernetes internal service DNS.

## 19.4 Deploy Grafana

```bash
helm upgrade --install grafana grafana/grafana \
  --version 10.5.15 \
  -n monitoring \
  -f helm/grafana-values.yaml \
  --wait --timeout 5m
```

<img width="975" height="402" alt="image" src="https://github.com/user-attachments/assets/ee7f2758-008e-4c93-b023-e905d661907a" />


## 19.5 Verify Grafana

```bash
kubectl get pods -n monitoring

kubectl get svc grafana -n monitoring
```

Grafana should be Running.

<img width="975" height="226" alt="image" src="https://github.com/user-attachments/assets/d8b3b75c-73c9-4f35-a6b2-6cd22aca9989" />


# 20. Grafana Access Through SSH Tunneling

## 20.1 Why SSH Tunneling?

Grafana is configured as a ClusterIP service.

It is not directly exposed to the public internet.

To access Grafana securely, Kubernetes port forwarding is combined with an SSH local tunnel.

## 20.2 Start Kubernetes Port Forwarding

On the EC2 terminal:

```bash
kubectl port-forward -n monitoring \
  svc/grafana 3000:80 --address 127.0.0.1
```

<img width="975" height="122" alt="image" src="https://github.com/user-attachments/assets/7b3b9947-378d-4b85-a53d-a5e220f93fb7" />


Keep this terminal running.

## 20.3 Establish the SSH Tunnel

On the local Windows PowerShell terminal:

```powershell
ssh -i "PATH_TO_YOUR_KEY.pem" `
  -N -L 3000:127.0.0.1:3000 ubuntu@EC2_PUBLIC_IP
```

Keep the SSH session running.

## 20.4 Access Grafana

Open the browser:

```text
http://localhost:3000
```

<img width="975" height="450" alt="image" src="https://github.com/user-attachments/assets/fa3355d3-a65e-4e0b-ae2b-c9fa054f3e81" />


Credentials:

```text
Username: admin
Password: The password created in Section 19
```

<img width="975" height="434" alt="image" src="https://github.com/user-attachments/assets/986ee583-4c93-477a-88de-5926852422e0" />


## 20.5 Verify Datasources

In Grafana:

1. Open Connections.
2. Select Data sources.
3. Verify Prometheus.
4. Verify Loki.
5. Verify Tempo.
6. Test each datasource.

All three datasources should be accessible.

---

<img width="975" height="368" alt="image" src="https://github.com/user-attachments/assets/1539ca04-3eda-4c99-8c51-fa752486eae3" />


# 21. End-to-End Metrics Verification

The objective is to confirm that FastAPI metrics are being scraped and stored by Prometheus.

## 21.1 Generate Application Requests

Use the traffic generation script:

```bash
bash scripts/generate-traffic.sh
```

The script is included in the repository to generate test application traffic.

You can also test individual endpoints using Kubernetes port forwarding or execute requests from inside the application pod.

## 21.2 Access Prometheus

Start port forwarding:

```bash
kubectl port-forward -n monitoring \
  svc/prometheus-server 9090:80 --address 127.0.0.1
```

Open another EC2 terminal.

Check application metrics:

```bash
curl -sG http://127.0.0.1:9090/api/v1/query \
  --data-urlencode 'query=app_requests_total' | jq
```

Check the request rate:

```promql
sum(rate(app_requests_total[5m]))
```

Check HTTP 500 requests:

```promql
sum(rate(app_requests_total{status="500"}[5m]))
```

Check request duration:

```promql
app_request_duration_seconds_bucket
```

The application metrics should be available in Prometheus.

## 21.3 Verify Through Grafana

1. Open Grafana.
2. Navigate to Explore.
3. Select Prometheus.
4. Enter a PromQL query.
5. Run the query.
6. Verify that application metrics are returned.

**Expected result:** Application request counters and duration metrics should be visible.

<img width="975" height="410" alt="image" src="https://github.com/user-attachments/assets/a67bb4c9-daec-4baf-8157-dcf2129f6d95" />

<img width="975" height="495" alt="image" src="https://github.com/user-attachments/assets/58b03864-2833-4364-92f0-5fe0cda3f6ef" />


# 22. End-to-End Logs Verification

## 22.1 Understand the Log Collection Flow

The FastAPI application writes structured logs to stdout.

Kubernetes stores the container logs.

Grafana Alloy discovers the application pod and collects its logs.

Alloy forwards them to Loki.

Grafana queries Loki using LogQL.

## 22.2 Verify Application Logs

```bash
kubectl logs -n observability-demo \
  deployment/fastapi-observability --tail=20
```

The output should contain JSON application log entries.

Verify that trace IDs and span IDs are present in application logs.

## 22.3 Verify Alloy

Check Alloy pods:

```bash
kubectl get pods -n monitoring
```

Check Alloy's metrics endpoint:

```bash
kubectl port-forward -n monitoring \
  svc/alloy 12345:12345 --address 127.0.0.1
```

In another terminal:

```bash
curl -s http://127.0.0.1:12345/metrics | \
  grep -E 'loki_write_sent_entries_total|loki_write_dropped_entries_total|loki_write_batch_retries_total'
```

Useful metrics include:

- `loki_write_sent_entries_total`
- `loki_write_dropped_entries_total`
- `loki_write_batch_retries_total`

A growing sent-entry count and zero dropped entries are good indicators of successful log delivery.

## 22.4 Verify Loki Directly

Start port forwarding:

```bash
kubectl port-forward -n monitoring \
  svc/loki 3100:3100 --address 127.0.0.1
```

Query Loki:

```bash
START=$(($(date +%s)-3600))
END=$(date +%s)

curl -sSG 'http://127.0.0.1:3100/loki/api/v1/query_range' \
  --data-urlencode 'query={instance=~".*fastapi-observability.*"}' \
  --data-urlencode "start=${START}" \
  --data-urlencode "end=${END}" \
  --data-urlencode 'limit=10' | jq
```

The returned data should include FastAPI application log streams.

## 22.5 Query Logs in Grafana

1. Open Grafana.
2. Navigate to Explore.
3. Select Loki.
4. Enter:

```logql
{instance=~".*fastapi-observability.*"}
```

5. Run the query.

The FastAPI JSON logs should appear.

**Important troubleshooting note:** In this deployment, the pod identity appeared in the `instance` label rather than a `pod` label. Filtering with the wrong label returned no logs even though Alloy was successfully delivering them.

Use the actual labels returned by Loki when writing LogQL queries.

<img width="975" height="442" alt="image" src="https://github.com/user-attachments/assets/a27edde9-f099-488c-bf24-4cfcdd128a71" />


<img width="975" height="450" alt="image" src="https://github.com/user-attachments/assets/58ba5a9b-453a-4b28-b4a0-877541c67f2b" />


# 23. End-to-End Distributed Tracing Verification

## 23.1 Understand Trace Generation

The FastAPI application is instrumented with OpenTelemetry.

When an HTTP request arrives, the instrumentation creates trace information.

The custom `/work` endpoint also creates a business-operation span.

The application exports traces using OTLP gRPC.

## 23.2 Trace Data Flow

```text
HTTP Request
     |
     |
FastAPI Instrumentation
     |
     |
OpenTelemetry SDK
     |
     | OTLP gRPC
     |
OTel Collector
     |
     | OTLP gRPC
     |
    Tempo
     |
     |
   Grafana
```

## 23.3 Generate Traces

Execute requests inside the application pod:

```bash
kubectl exec -n observability-demo \
  deployment/fastapi-observability -- \
  python -c '
import urllib.request
for i in range(10):
    urllib.request.urlopen("http://127.0.0.1:8000/work")
'
```

This generates multiple application traces.

## 23.4 Verify OpenTelemetry Collector

```bash
kubectl logs -n monitoring \
  deployment/otel-collector --tail=100
```

Look for debug exporter output indicating received resource spans.

For example:

```text
ResourceSpans
ScopeSpans
Spans
```

This confirms that trace data is reaching the Collector.

## 23.5 Verify Tempo in Grafana

1. Open Grafana.
2. Navigate to Explore.
3. Select Tempo.
4. Search for the service:

```text
fastapi-observability-app
```

5. Select a recent time range.
6. Run the search.
7. Open an individual trace.

Verify:

- Trace ID.
- Span ID.
- Service name.
- Span duration.
- Parent-child span relationships.
- Custom business-operation span.

**Expected result:** Traces generated by the FastAPI application should appear in Tempo through the OpenTelemetry Collector.


<img width="975" height="439" alt="image" src="https://github.com/user-attachments/assets/f0003a97-e14f-46e8-9290-a382a0cbc28c" />

<img width="975" height="441" alt="image" src="https://github.com/user-attachments/assets/8cbfc279-45b4-4278-8168-d6193fcddda7" />



# 24. Metrics, Logs, and Traces Correlation

One of the most important objectives of this project is understanding how metrics, logs, and traces complement each other.

Each telemetry type provides a different perspective.

| Telemetry | Question Answered |
|---|---|
| Metrics | What is happening? |
| Logs | What happened? |
| Traces | Where did the request spend its time? |

## 24.1 Example Troubleshooting Scenario

Assume users report that the FastAPI application is responding slowly.

An SRE engineer can investigate using the following workflow.

**Step 1: Check Metrics**

Use Prometheus to investigate request rates, error rates, and latency.

Example:

```promql
sum(rate(app_requests_total[5m]))
```

**Step 2: Investigate Logs**

Open Loki in Grafana Explore.

Search for the application:

```logql
{instance=~".*fastapi-observability.*"}
```

Inspect JSON log entries and their trace IDs.

**Step 3: Investigate Traces**

Open Tempo and search for the application service.

Find the corresponding trace and inspect its spans.

Identify which operation consumed the most time.

**Step 4: Correlate the Information**

Use the trace ID present in the application logs to locate the corresponding distributed trace.

This allows the engineer to move from an application metric to the relevant log entry and then to the detailed execution trace.

**Note:** The application emits trace IDs in structured logs, and all three backends are available in Grafana. This project establishes the correlation information; automatic trace-to-logs navigation and exemplars are additional Grafana configuration features and are not assumed to be enabled automatically.

# 25. Prometheus Alerting Configuration

## 25.1 Why Alerting?

Monitoring dashboards help engineers understand application behavior.

However, engineers should not have to continuously watch dashboards to identify failures.

Alerting automatically detects configured conditions and notifies the responsible team.

In this project, Prometheus evaluates an alert rule based on the FastAPI HTTP 500 request rate.

## 25.2 Alert Rule

File: `helm/teams-alerts-values.yaml`

The alert rule is:

```yaml
serverFiles:
  alerting_rules.yml:
    groups:
      - name: fastapi-alerts
        rules:
          - alert: FastAPIHighErrorRate
            expr: sum(rate(app_requests_total{status="500"}[5m])) > 0
            for: 30s
            labels:
              severity: critical
            annotations:
              summary: "FastAPI application is returning HTTP 500 errors"
              description: "The FastAPI application has recorded HTTP 500 responses."
```

## 25.3 Understand the PromQL Expression

```promql
sum(rate(app_requests_total{status="500"}[5m])) > 0
```

Explanation:

- `app_requests_total`: Application request counter.
- `status="500"`: Selects HTTP 500 responses.
- `[5m]`: Evaluates the counter over a five-minute window.
- `rate()`: Calculates the per-second average increase.
- `sum()`: Aggregates matching time series.
- `> 0`: Checks whether the error rate is positive.

The `for: 30s` condition requires the expression to remain true for 30 seconds before the alert fires.

## 25.4 Alert States

| State | Meaning |
|---|---|
| Inactive | Alert condition is not currently met |
| Pending | Condition is met, but the `for` duration has not elapsed |
| Firing | Condition has remained true for the configured duration |

# 26. Microsoft Teams Notification Integration

## 26.1 Objective

The objective is to receive application alerts in Microsoft Teams instead of relying only on Grafana dashboards.

The integration uses:

- Prometheus alert rules.
- Alertmanager.
- Microsoft Teams Workflows.
- A Teams webhook URL stored in a Kubernetes Secret.

## 26.2 Create a Microsoft Teams Channel

1. Open Microsoft Teams.
2. Create a Team for observability notifications.
3. Create a channel named `alerts`.
4. Add the required team members.

In this implementation, the Team is named:

```text
SRE Observability Alerts
```

The channel is:

```text
alerts
```

<img width="975" height="300" alt="image" src="https://github.com/user-attachments/assets/f10cb427-5b8e-4cce-bb19-af3aa4183f42" />


<img width="975" height="568" alt="image" src="https://github.com/user-attachments/assets/1fdd1c52-71f2-473f-ad40-eb28397f4e43" />


## 26.3 Create a Teams Workflow Webhook

1. Open the Teams Workflows application.
2. Select the workflow template for sending webhook alerts to a channel.
3. Configure the target Team.
4. Select the `alerts` channel.
5. Create the workflow.
6. Copy the generated webhook URL.

Keep the webhook URL private.

Do not commit it to GitHub or include it in the README.

## 26.4 Store the Webhook URL in Kubernetes

The webhook URL is stored in a Kubernetes Secret.

Create the Secret:

```bash
umask 077

read -s -p "Paste Teams webhook URL: " TEAMS_WEBHOOK
echo

printf '%s' "$TEAMS_WEBHOOK" > /tmp/teams-webhook-url

unset TEAMS_WEBHOOK

kubectl create secret generic teams-webhook \
  -n monitoring \
  --from-file=url=/tmp/teams-webhook-url \
  --dry-run=client -o yaml | kubectl apply -f -

rm -f /tmp/teams-webhook-url
```

Verify only the Secret metadata:

```bash
kubectl get secret teams-webhook -n monitoring
```

Do not print the Secret data.

## 26.5 Alertmanager Teams Configuration

The Teams integration is maintained in:

```text
helm/teams-alerts-values.yaml
```

Important configuration:

```yaml
alertmanager:
  extraSecretMounts:
    - name: teams-webhook
      mountPath: /etc/alertmanager/secrets/teams-webhook
      subPath: ""
      secretName: teams-webhook
      readOnly: true

  config:
    enabled: true
    global: {}
    route:
      receiver: teams
      group_by:
        - alertname
      group_wait: 10s
      group_interval: 30s
      repeat_interval: 1h
    receivers:
      - name: teams
        msteamsv2_configs:
          - webhook_url_file: /etc/alertmanager/secrets/teams-webhook/url
            send_resolved: true
    templates:
      - /etc/alertmanager/*.tmpl
```

### Important configuration details

**extraSecretMounts**

Mounts the Kubernetes Secret inside the Alertmanager container.

**webhook_url_file**

Reads the webhook URL from the mounted Secret file.

**msteamsv2_configs**

Uses the Alertmanager Microsoft Teams Workflows integration.

**send_resolved: true**

Enables resolved alert notifications in addition to firing notifications.

**group_by**

Groups notifications by alert name.

## 26.6 Apply the Teams Configuration

Apply both Prometheus values files:

```bash
helm upgrade prometheus \
  prometheus-community/prometheus \
  --version 31.2.0 \
  -n monitoring \
  -f helm/prometheus-values.yaml \
  -f helm/teams-alerts-values.yaml \
  --wait --timeout 5m
```

For a fresh installation, use `helm upgrade --install` instead.

Verify Alertmanager:

```bash
kubectl get pods -n monitoring
```

Check Alertmanager logs:

```bash
kubectl logs -n monitoring prometheus-alertmanager-0 \
  -c alertmanager --since=10m
```

Verify readiness:

```bash
kubectl exec -n monitoring prometheus-alertmanager-0 \
  -c alertmanager -- \
  wget -qO- http://127.0.0.1:9093/-/ready
```

Expected:

```text
OK
```

# 27. End-to-End Alert Testing

## 27.1 Verify Prometheus Has Loaded the Rule

Start Prometheus port forwarding:

```bash
kubectl port-forward -n monitoring \
  svc/prometheus-server 9090:80 --address 127.0.0.1
```

<img width="975" height="195" alt="image" src="https://github.com/user-attachments/assets/157a26e5-ed02-4b97-a43b-2839eecda11d" />


In another terminal:

```bash
curl -s http://127.0.0.1:9090/api/v1/rules | \
jq '.data.groups[].rules[] |
select(.name=="FastAPIHighErrorRate") |
{name, state, health, alerts}'
```

The rule should appear with healthy evaluation status.

## 27.2 Verify Application Metrics

```bash
curl -sG http://127.0.0.1:9090/api/v1/query \
  --data-urlencode 'query=app_requests_total' | jq
```

Verify that a series with `status="500"` exists.

## 27.3 Generate HTTP 500 Errors

Execute:

```bash
kubectl exec -n observability-demo \
  deployment/fastapi-observability -- \
  python -c '
import urllib.request
for i in range(10):
    try:
        urllib.request.urlopen("http://127.0.0.1:8000/error")
    except Exception:
        pass
print("Generated 10 HTTP 500 requests")
'
```

## 27.4 Verify Error Rate

Allow Prometheus to scrape the application and evaluate the rule.

Then query:

```bash
curl -sG http://127.0.0.1:9090/api/v1/query \
  --data-urlencode \
  'query=sum(rate(app_requests_total{status="500"}[5m]))' | \
jq '.data.result'
```

A positive value indicates that HTTP 500 requests are being recorded over the five-minute window.

## 27.5 Verify Alert State

```bash
curl -s http://127.0.0.1:9090/api/v1/rules | \
jq '.data.groups[].rules[] |
select(.name=="FastAPIHighErrorRate") |
{name, state, alerts}'
```

The alert should transition:

```text
INACTIVE
   |
   v
PENDING
   |
   v
FIRING
```

## 27.6 Verify Alertmanager

Start port forwarding:

```bash
kubectl port-forward -n monitoring \
  svc/prometheus-alertmanager 9093:9093 \
  --address 127.0.0.1
```

In another terminal:

```bash
curl -s http://127.0.0.1:9093/api/v2/alerts | jq
```

The firing alert should appear in Alertmanager.

## 27.7 Verify Microsoft Teams Notification

Open the Teams `alerts` channel.

The expected notification contains:

```text
[FIRING:1] FastAPIHighErrorRate (critical)

Labels:
- alertname = FastAPIHighErrorRate
- severity = critical

Annotations:
- description = The FastAPI application has recorded HTTP 500 responses.
- summary = FastAPI application is returning HTTP 500 errors
```


This confirms the end-to-end alert notification path:

```text
FastAPI
   |
   v
Prometheus Metrics
   |
   v
Prometheus Alert Rule
   |
   v
Alertmanager
   |
   v
Teams Workflow Webhook
   |
   v
Microsoft Teams Channel
```

**Actual implementation result:** The `FastAPIHighErrorRate` firing notification was successfully received in the Microsoft Teams channel.

---

<img width="975" height="596" alt="image" src="https://github.com/user-attachments/assets/0654af6d-6691-4ae8-934e-876544b4e0a2" />


<img width="975" height="351" alt="image" src="https://github.com/user-attachments/assets/7f8cb1ab-cc4a-48d7-b766-f9ba2b0c5211" />


# 28. Troubleshooting and Lessons Learned

This section documents practical troubleshooting performed during the implementation.

## 28.1 Kubernetes Pod Is Not Running

Check:

```bash
kubectl get pods -A

kubectl describe pod POD_NAME -n NAMESPACE

kubectl logs POD_NAME -n NAMESPACE
```

Look for:

- Image pull errors.
- Configuration errors.
- Resource limits.
- Failed probes.
- Container startup failures.

For the local application image, verify:

```bash
sudo k3s ctr images list | grep fastapi
```

Because the Deployment uses `imagePullPolicy: Never`, the image must be imported into K3s containerd.

## 28.2 Application Logs Are Not Visible in Grafana

First verify the application logs:

```bash
kubectl logs -n observability-demo \
  deployment/fastapi-observability --tail=20
```

Check Alloy:

```bash
kubectl get pods -n monitoring

kubectl logs -n monitoring \
  -l app.kubernetes.io/name=alloy \
  --all-containers --tail=50
```

Check Loki:

```bash
kubectl get pods -n monitoring

kubectl get svc loki -n monitoring
```

Inspect Loki labels before constructing a LogQL query.

In this implementation, the application pod identity was present in the `instance` label.

The working query was:

```logql
{instance=~".*fastapi-observability.*"}
```

Do not assume that every Alloy deployment uses a `pod` label.

## 28.3 Alloy Is Running but Logs Are Not Visible

Inspect Alloy's metrics:

```bash
kubectl port-forward -n monitoring \
  svc/alloy 12345:12345 --address 127.0.0.1
```

Then:

```bash
curl -s http://127.0.0.1:12345/metrics | \
grep -E 'loki_write_sent_entries_total|loki_write_dropped_entries_total|loki_write_batch_retries_total'
```

Interpretation:

- Increasing sent entries: logs are being forwarded.
- Zero dropped entries: no recorded drops.
- Zero retries: no recorded batch retry failures.

A successful HTTP 204 response from Loki is another indication that the log write was accepted.

## 28.4 Traces Are Not Visible in Tempo

Verify the application pod:

```bash
kubectl get pods -n observability-demo
```

Verify Collector:

```bash
kubectl get pods -n monitoring

kubectl logs -n monitoring \
  deployment/otel-collector --tail=100
```

Check that the application OTLP endpoint is correct:

```text
otel-collector.monitoring.svc.cluster.local:4317
```

Check that the Collector exporter endpoint is correct:

```text
tempo.monitoring.svc.cluster.local:4317
```

Generate fresh application traffic and search the correct service name in Grafana Tempo:

```text
fastapi-observability-app
```

## 28.5 Grafana Is Not Opening in the Browser

Verify the Grafana pod:

```bash
kubectl get pods -n monitoring
```

Verify the Service:

```bash
kubectl get svc grafana -n monitoring
```

Restart port forwarding if necessary:

```bash
kubectl port-forward -n monitoring \
  svc/grafana 3000:80 --address 127.0.0.1
```

Verify from EC2:

```bash
curl -I http://127.0.0.1:3000/login
```

Verify the local Windows tunnel:

```powershell
Test-NetConnection 127.0.0.1 -Port 3000
```

If the EC2 endpoint works but the Windows connection fails, check that the SSH local tunnel is running.

## 28.6 Prometheus Alert Remains Inactive

Check whether the metric exists:

```bash
curl -sG http://127.0.0.1:9090/api/v1/query \
  --data-urlencode 'query=app_requests_total' | jq
```

Check the exact alert expression:

```promql
sum(rate(app_requests_total{status="500"}[5m])) > 0
```

Generate new HTTP 500 requests.

Remember:

- A counter's total value alone does not mean its rate is currently positive.
- Prometheus needs new samples to calculate the rate.
- The five-minute window and the alert's `for` duration both affect when the alert fires.

## 28.7 Alertmanager Is Not Sending Teams Notifications

Check:

```bash
kubectl get secret teams-webhook -n monitoring
```

Check Alertmanager logs:

```bash
kubectl logs -n monitoring prometheus-alertmanager-0 \
  -c alertmanager --since=10m
```

Verify:

- The Teams Workflow is active.
- The correct Team and channel are selected.
- The Secret exists in the monitoring namespace.
- The Secret is mounted into Alertmanager.
- The `webhook_url_file` path matches the mounted Secret.
- Alertmanager has loaded the expected configuration.
- The alert is actually firing.

Never print the webhook URL while troubleshooting.

# 29. Security Considerations

Security is important even in a practice environment.

The following practices were used in this project:

1. EC2 SSH access is restricted to the user's public IP.
2. Observability services use ClusterIP Services.
3. Grafana is accessed using SSH tunneling.
4. Grafana administrator credentials are stored in a Kubernetes Secret.
5. Microsoft Teams webhook credentials are stored in a Kubernetes Secret.
6. Private SSH keys are not committed to GitHub.
7. `.gitignore` excludes secrets and generated files.
8. The FastAPI container runs as a non-root user.
9. Buildah is used without requiring a separate Docker daemon.

**Important:** Kubernetes Secrets are base64-encoded by default, not automatically encrypted at rest in every configuration. For production, use appropriate Kubernetes encryption at rest, RBAC, external secret management, and secure secret rotation.

# 30. Complete Deployment Verification

After deploying all components, use the following commands to verify the environment.

## 30.1 Verify Kubernetes Nodes

```bash
kubectl get nodes -o wide
```

## 30.2 Verify Application

```bash
kubectl get pods -n observability-demo

kubectl get svc -n observability-demo

kubectl logs -n observability-demo \
  deployment/fastapi-observability --tail=20
```

## 30.3 Verify Monitoring Components

```bash
kubectl get pods -n monitoring

kubectl get svc -n monitoring

kubectl get pvc -n monitoring
```

Expected components include:

- Alloy.
- Grafana.
- Loki.
- OpenTelemetry Collector.
- Prometheus Server.
- Alertmanager.
- Kube State Metrics.
- Node Exporter.
- Tempo.

All required pods should be Running and ready.

## 30.4 Verify Helm Releases

```bash
helm list -n monitoring
```

## 30.5 Verify Resource Utilization

```bash
kubectl top nodes

kubectl top pods -n monitoring

kubectl top pods -n observability-demo
```

## 30.6 Final Validation Checklist

- [x] AWS EC2 instance provisioned.
- [x] K3s installed and node Ready.
- [x] Helm configured.
- [x] FastAPI image built and imported into containerd.
- [x] FastAPI application deployed.
- [x] Prometheus deployed.
- [x] Loki deployed.
- [x] Grafana Alloy deployed.
- [x] OpenTelemetry Collector deployed.
- [x] Tempo deployed.
- [x] Grafana deployed.
- [x] Prometheus datasource configured.
- [x] Loki datasource configured.
- [x] Tempo datasource configured.
- [x] Application metrics verified.
- [x] Application logs verified.
- [x] Distributed traces verified.
- [x] Prometheus alert rule created.
- [x] Alertmanager configured.
- [x] Microsoft Teams webhook configured.
- [x] Firing alert notification received in Teams.

# 31. Project Limitations and Production Considerations

This project is designed as a practical SRE learning environment.

It is not intended to be a production-ready highly available architecture.

The following considerations would be required for production:

| Area | Current Lab | Production Consideration |
|---|---|---|
| Kubernetes | Single-node K3s | Multi-node HA Kubernetes |
| Metrics | Local Prometheus storage | Durable, scalable metrics storage |
| Logs | SingleBinary Loki | Scalable Loki deployment |
| Traces | Local Tempo storage | Distributed trace storage |
| Grafana | Single replica | HA and persistent storage |
| Secrets | Kubernetes Secrets | External secret manager and encryption |
| Alerting | One Teams receiver | Multiple receivers and escalation policies |
| Availability | Single EC2 instance | Multi-AZ infrastructure |
| Backups | No backup strategy | Automated backups and recovery testing |
| Security | SSH-restricted access | Complete production security controls |
| Deployment | Helm and kubectl | Automated CI/CD and GitOps |

Additional improvements could include:

- Kubernetes service-level objectives.
- Application latency SLOs.
- Error-budget monitoring.
- Grafana dashboards for infrastructure and application metrics.
- Trace-to-logs navigation.
- OpenTelemetry metrics and log pipelines.
- Persistent Grafana storage.
- TLS and authentication for internal observability endpoints.
- Automated deployment through a CI/CD pipeline.
- Centralized monitoring for multiple Kubernetes clusters.

# 32. Cleanup and AWS Resource Deletion

This project was created as a temporary learning environment.

Once all documentation and GitHub updates are complete, the infrastructure can be deleted.

## 32.1 Uninstall Helm Releases

```bash
helm uninstall grafana -n monitoring

helm uninstall otel-collector -n monitoring

helm uninstall tempo -n monitoring

helm uninstall alloy -n monitoring

helm uninstall loki -n monitoring

helm uninstall prometheus -n monitoring
```

## 32.2 Delete Kubernetes Namespaces

```bash
kubectl delete namespace observability-demo

kubectl delete namespace monitoring
```

Namespace deletion also removes the namespaced Kubernetes resources and Secrets.

Check:

```bash
kubectl get namespaces

kubectl get pvc -A
```

## 32.3 Remove the EC2 Instance

After preserving the GitHub repository:

1. Open the AWS EC2 console.
2. Select the EC2 instance.
3. Terminate the instance.
4. Verify whether the root EBS volume was deleted.
5. Remove any unused EBS volumes.
6. Remove unused security groups and key pairs if no longer required.
7. Check Elastic IP allocations and public IPv4 charges.
8. Review AWS Billing and Cost Explorer.

**Important:** Terminating an EC2 instance does not necessarily remove every associated AWS resource. Check EBS volumes, Elastic IPs, snapshots, and other resources separately.

# 33. Final Project Outcome

This project demonstrates an integrated observability solution for a Kubernetes-hosted application.

The FastAPI application generates metrics, structured logs, and distributed traces.

Prometheus collects application metrics and evaluates alert rules.

Grafana Alloy discovers Kubernetes pods and forwards container logs to Loki.

The OpenTelemetry Collector receives traces from the application and forwards them to Tempo.

Grafana provides a unified interface to explore metrics, logs, and traces.

Alertmanager routes application alerts to Microsoft Teams through a Teams Workflow webhook.

The end-to-end implementation successfully demonstrated:

- Application metrics collection.
- Kubernetes container log collection.
- Distributed trace generation and storage.
- Unified observability through Grafana.
- Application error detection through Prometheus.
- Alert routing through Alertmanager.
- Successful Microsoft Teams firing notification delivery.

**The main learning outcome:** Metrics identify that something is wrong, logs help explain what happened, traces help identify where the problem occurred, and alerting ensures that the responsible team is notified.

---

## Author's Note

This project was implemented as a hands-on SRE/DevOps learning exercise to understand how modern observability components work together in a Kubernetes environment.

The focus was on building and verifying the complete telemetry pipeline rather than deploying individual tools independently.

Repository: https://github.com/SaiKumar7596/k3s-full-stack-observability-lab
