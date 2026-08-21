# Two-Tier Employee Directory (Flask + MySQL) with Docker & Jenkins CI/CD

A simple two-tier web application demonstrating a full DevOps workflow:
containerized Flask app + MySQL database, orchestrated with Docker Compose,
and deployed via a Jenkins CI/CD pipeline.

## Architecture

```
GitHub push --> Jenkins (Checkout -> Build -> Test -> Push -> Deploy)
                                            |
                                     Docker Hub (image registry)
                                            |
                              docker-compose up on target host
                                            |
              ┌─────────────────────────────────────────────┐
              │  Tier 1: Flask App  (web, port 5000)         │
              │  Tier 2: MySQL 8.0  (db, port 3306)          │
              └─────────────────────────────────────────────┘
```

## Features

- CRUD interface for managing employee records (name, role, status)
- MySQL persistence with a named Docker volume
- Health check endpoint (`/health`) for readiness probes and smoke tests
- Retry logic so the app waits for MySQL to become available
- Jenkins pipeline: build, test, push to Docker Hub, deploy

## Tech Stack

- **Frontend/Backend:** Flask, Jinja2
- **Database:** MySQL 8.0
- **Containerization:** Docker, Docker Compose
- **CI/CD:** Jenkins (declarative pipeline)

## Project Structure

```
two-tier-app/
├── app/
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── add.html
│       └── edit.html
├── db/
│   └── init.sql
├── docker-compose.yml
├── Jenkinsfile
└── README.md
```

## Running Locally

1. Clone the repo:
   ```bash
   git clone <your-repo-url>
   cd two-tier-app
   ```

2. Start everything with Docker Compose:
   ```bash
   docker-compose up -d --build
   ```

3. Visit **http://localhost:5000**

4. Check health:
   ```bash
   curl http://localhost:5000/health
   ```

5. Tear down:
   ```bash
   docker-compose down -v
   ```

## Setting Up Jenkins CI/CD

1. Run Jenkins in Docker:
   ```bash
   docker run -d --name jenkins \
     -p 8080:8080 -p 50000:50000 \
     -v jenkins_home:/var/jenkins_home \
     -v /var/run/docker.sock:/var/run/docker.sock \
     jenkins/jenkins:lts
   ```

2. Unlock Jenkins and install suggested plugins + **Docker Pipeline** plugin.

3. Add credentials in **Manage Jenkins > Credentials**:
   - `dockerhub-creds`: Docker Hub username/password (or access token)

4. Create a new **Pipeline** job pointing at this repo, using the included `Jenkinsfile`.

5. Add a GitHub webhook (`http://<jenkins-host>:8080/github-webhook/`) so pushes trigger builds automatically.

6. Update `IMAGE_NAME` in the `Jenkinsfile` to your own Docker Hub username.

## Environment Variables (Flask app)

| Variable      | Default          | Description                  |
|---------------|------------------|-------------------------------|
| DB_HOST       | db               | MySQL hostname                |
| DB_USER       | root             | MySQL user                    |
| DB_PASSWORD   | rootpass         | MySQL password                |
| DB_NAME       | employees_db     | MySQL database name           |
| DB_PORT       | 3306             | MySQL port                    |
| SECRET_KEY    | dev-secret-key   | Flask session secret          |

## Next Steps / Improvements

- Add an Nginx reverse proxy in front of Flask
- Move secrets to Jenkins Credentials Binding / a `.env` file (not committed)
- Add automated unit tests with `pytest` run in the Jenkins Test stage
- Deploy to a cloud VM (EC2, DigitalOcean) instead of localhost
- Add a `docker-compose.override.yml` for local dev vs. production
