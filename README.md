# Demo Python Application

A simple Flask web application designed for containerization demos. This application provides a web interface and REST API endpoints to demonstrate Docker containerization.

## Features

- 🌐 Web interface with application status
- 🔌 REST API endpoints for health checks and info
- 🐳 Docker-ready with optimized Dockerfile
- 📊 Container detection (shows if running in Docker or locally)

## Prerequisites

### For Local Development
- Python 3.11 or higher
- pip (Python package manager)

### For Docker
- Docker installed and running
- Docker Compose (optional)

## Quick Start

### Option 1: Run Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Access the application:**
   - Open your browser and navigate to: `http://localhost:5000`

### Option 2: Run with Docker

1. **Build the Docker image:**
   ```bash
   docker build -t demo-python-app .
   ```

2. **Run the container:**
   ```bash
   docker run -p 5000:5000 demo-python-app
   ```

3. **Access the application:**
   - Open your browser and navigate to: `http://localhost:5000`

### Option 3: Run with Docker (detached mode)

```bash
docker run -d -p 5000:5000 --name demo-app demo-python-app
```

To view logs:
```bash
docker logs demo-app
```

To stop the container:
```bash
docker stop demo-app
docker rm demo-app
```

## API Endpoints

### Home Page
- **URL:** `/`
- **Method:** GET
- **Description:** Web interface showing application status and available endpoints

### Health Check
- **URL:** `/api/health`
- **Method:** GET
- **Response:**
  ```json
  {
    "status": "healthy",
    "timestamp": "2026-04-27T21:50:00.000000",
    "service": "demo-python-app"
  }
  ```

### Application Info
- **URL:** `/api/info`
- **Method:** GET
- **Response:**
  ```json
  {
    "app_name": "Demo Python Application",
    "version": "1.0.0",
    "python_version": "3.11.x",
    "environment": "docker",
    "timestamp": "2026-04-27T21:50:00.000000"
  }
  ```

## Project Structure

```
.
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── Dockerfile         # Docker configuration
├── .dockerignore      # Docker ignore patterns
└── README.md          # This file
```

## Docker Commands Reference

### Build
```bash
docker build -t demo-python-app .
```

### Run
```bash
docker run -p 5000:5000 demo-python-app
```

### Run with custom port
```bash
docker run -p 8080:5000 -e PORT=5000 demo-python-app
```

### List running containers
```bash
docker ps
```

### Stop container
```bash
docker stop <container_id>
```

### Remove container
```bash
docker rm <container_id>
```

### Remove image
```bash
docker rmi demo-python-app
```

## Environment Variables

- `PORT`: Port number for the application (default: 5000)
- `FLASK_APP`: Flask application entry point (default: app.py)

## Development

To run in development mode with auto-reload:

```bash
export FLASK_ENV=development
python app.py
```

## Troubleshooting

### Port already in use
If port 5000 is already in use, you can run on a different port:
```bash
docker run -p 8080:5000 demo-python-app
```
Then access at `http://localhost:8080`

### Container won't start
Check logs:
```bash
docker logs <container_id>
```

### Permission denied
On Linux, you may need to run Docker commands with `sudo` or add your user to the docker group.

## License

This is a demo application for educational purposes.

## Author

Created for containerization demonstrations.