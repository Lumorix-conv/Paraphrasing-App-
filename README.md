# Paraphrasing App with LLM Integration

## Project Overview

This project implements a web application that fetches summaries from Wikipedia for a given topic and then paraphrases these summaries using a Language Model (LLM) backend. The application is designed with a clear separation of concerns, utilizing a FastAPI backend for API logic and a Streamlit frontend for the user interface. The entire system is containerized using Docker and configured for automated deployment to a Kubernetes cluster via GitLab CI/CD.

## Core Workflow

1.  **User Input**: The user enters a topic into the Streamlit web interface.
2.  **Summary Fetching**: The FastAPI backend makes a request to the Wikipedia REST API to retrieve a summary for the specified topic.
3.  **LLM Paraphrasing**: The retrieved summary is then sent to a local LLM backend (simulated with a mock service for development) for paraphrasing.
4.  **Display Results**: The Streamlit frontend displays both the original Wikipedia summary and the AI-paraphrased version to the user.

## Tech Stack

*   **Frontend**: [Streamlit](https://streamlit.io/) (Python framework for rapid web app development)
*   **Backend**: [FastAPI](https://fastapi.tiangolo.com/) (Python web framework for building APIs)
*   **External API**: [Wikipedia REST API](https://www.mediawiki.org/wiki/REST_API) (public, no authentication required)
*   **LLM Backend**: Placeholder for a university-provided local LLM API (mocked for development and testing)
*   **Containerization**: [Docker](https://www.docker.com/)
*   **CI/CD**: [GitLab CI/CD](https://docs.gitlab.com/ee/ci/)
*   **Orchestration**: [Kubernetes (K8s)](https://kubernetes.io/)

## Project Structure

```
paraphrasing-app/
├── backend/                  # FastAPI backend service
│   ├── main.py               # Main FastAPI application
│   ├── requirements.txt      # Python dependencies for backend
│   ├── config.py             # Configuration settings
│   └── test_main.py          # Unit tests for backend API
├── frontend/                 # Streamlit frontend application
│   ├── app.py                # Main Streamlit application
│   ├── requirements.txt      # Python dependencies for frontend
│   ├── .streamlit/           # Streamlit configuration
│   │   ├── config.toml       # Streamlit server configuration
│   │   └── secrets.toml      # Streamlit secrets (e.g., backend URL)
│   └── test_app.py           # Simple test script for frontend
├── docker/                   # Dockerfiles for containerization
│   ├── backend.Dockerfile    # Dockerfile for FastAPI backend
│   └── frontend.Dockerfile   # Dockerfile for Streamlit frontend
├── k8s/                      # Kubernetes deployment manifests
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── llm-mock-deployment.yaml
│   └── llm-mock-service.yaml
├── .gitlab-ci.yml            # GitLab CI/CD pipeline configuration
├── docker-compose.yml        # Docker Compose for local development
└── README.md                 # Project documentation
```

## Local Development Setup

To run the application locally using Docker Compose, follow these steps:

1.  **Clone the repository** (or ensure you have the `paraphrasing-app` directory with all files):
    ```bash
    git clone <your-repo-url>
    cd paraphrasing-app
    ```

2.  **Build and run the services**: The `docker-compose.yml` file defines three services: `backend`, `frontend`, and `llm-mock`. The `llm-mock` service simulates the university's LLM API for local testing.
    ```bash
    docker-compose up --build
    ```

3.  **Access the application**:
    *   **Streamlit Frontend**: Open your web browser and navigate to `http://localhost:8501`.
    *   **FastAPI Backend (docs)**: Open your web browser and navigate to `http://localhost:8000/docs`.

### Important Notes for Local Development:

*   **LLM Mock**: The `llm-mock` service provides a static response. When integrating with your actual university LLM, you will need to update the `LLM_API_URL` and `LLM_API_KEY` environment variables in `docker-compose.yml` and the Kubernetes manifests.
*   **Streamlit Secrets**: The `frontend/.streamlit/secrets.toml` file is used by Streamlit to configure the backend URL. For local Docker Compose, it's configured to `http://backend:8000` (the service name within the Docker network). For local development outside Docker, you might need to change it to `http://localhost:8000`.

## Deployment to Kubernetes

The `k8s/` directory contains Kubernetes manifests for deploying the application components. These manifests are designed to be used with a CI/CD pipeline, such as the provided `.gitlab-ci.yml`.

### Kubernetes Components:

*   **`backend-deployment.yaml`**: Defines the deployment for the FastAPI backend.
*   **`backend-service.yaml`**: Defines a `ClusterIP` service for the backend, allowing internal communication within the cluster.
*   **`frontend-deployment.yaml`**: Defines the deployment for the Streamlit frontend.
*   **`frontend-service.yaml`**: Defines a `LoadBalancer` service for the frontend, exposing it externally. (You might need to change this to `NodePort` or use an Ingress controller depending on your cluster setup).
*   **`llm-mock-deployment.yaml`**: Defines the deployment for the LLM mock service.
*   **`llm-mock-service.yaml`**: Defines a `ClusterIP` service for the LLM mock, allowing the backend to communicate with it.

### GitLab CI/CD Pipeline (`.gitlab-ci.yml`)

The `.gitlab-ci.yml` file orchestrates the build, test, and deployment process:

*   **`build` stage**: Builds Docker images for both the backend and frontend services and pushes them to the GitLab Container Registry. The image tags include the commit SHA for versioning.
*   **`test` stage**: Runs unit tests for both backend (FastAPI) and frontend (Streamlit client) components.
*   **`deploy` stage**: (Manual trigger) Deploys the application to a Kubernetes cluster. This stage is currently commented out and requires configuration specific to your Kubernetes environment, including:
    *   `KUBECONFIG_BASE64` environment variable (base64 encoded kubeconfig).
    *   `kubectl` context configuration.
    *   Actual `kubectl apply` and `kubectl set image` commands to update deployments with new image tags.

### Environment Variables for Kubernetes:

*   **`LLM_API_URL`**: In `backend-deployment.yaml`, this is set to `http://llm-mock-service:8001` to communicate with the mock LLM service within the cluster. For a real LLM, this should point to its internal cluster service or external endpoint.
*   **`LLM_API_KEY`**: This should be stored as a Kubernetes Secret (e.g., `llm-api-secret`) and mounted into the backend deployment for security.
*   **`BACKEND_URL`**: In `frontend-deployment.yaml`, this is set to `http://backend-service:8000` to communicate with the backend service within the cluster.

## Usage Instructions

1.  Start the application (either via `docker-compose up` locally or after deploying to Kubernetes).
2.  Navigate to the Streamlit frontend in your web browser (e.g., `http://localhost:8501`).
3.  Enter a topic (e.g., "Artificial Intelligence", "Quantum Physics") into the input field.
4.  Click "Process Topic" (for complete workflow) or use the "Step by Step" options to fetch Wikipedia data and then paraphrase separately.
5.  View the original Wikipedia summary and the AI-paraphrased text.

## Important Considerations

*   **LLM Integration**: The current setup uses a simple HTTP mock server for the LLM. You will need to replace this with your university's actual LLM API endpoint and ensure proper authentication (`LLM_API_KEY`). The `main.py` in the backend is structured to easily integrate with an external LLM by adjusting the `LLM_API_URL` and `LLM_API_KEY` environment variables and potentially the payload format.
*   **Scalability**: Kubernetes deployments are configured with basic resource requests and limits. These should be adjusted based on the expected load and performance characteristics of your LLM and application.
*   **Security**: Ensure `LLM_API_KEY` is handled securely using Kubernetes Secrets and not hardcoded.
*   **Monitoring & Logging**: For a production environment, integrate proper monitoring and logging solutions (e.g., Prometheus, Grafana, ELK stack) with your Kubernetes cluster.

This project provides a robust foundation for your paraphrasing application, ready for further development and integration with your specific LLM backend.
