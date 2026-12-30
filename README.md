# TaskFlow — Docker-Based Task Management Web Application

A responsive Flask + SQLite task manager based on the submitted project proposal.

## Features
- Create, edit, complete/reopen, and delete tasks
- Search tasks by title or description
- Filter all, in-progress, and completed tasks
- Dashboard task counts
- SQLite persistence through a Docker named volume
- JSON task endpoint (`/api/tasks`) and health endpoint (`/health`)
- Production WSGI server (Gunicorn), container health check, non-root container user

## Run with Docker Compose
1. Install Docker Desktop (Windows/macOS) or Docker Engine + Compose (Linux).
2. Copy `.env.example` to `.env` and replace `SECRET_KEY` with a long random value.
3. From this directory run:

   ```bash
   docker compose up --build -d
   ```
4. Open http://localhost:5000
5. Check health: http://localhost:5000/health

Stop: `docker compose down`

Stop without deleting task data: `docker compose down` (the named volume remains).
To intentionally delete task data too: `docker compose down -v`.

## Run locally without Docker

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
DATABASE_PATH=./tasks.db python app.py
```

On Windows PowerShell, set the variable first: `$env:DATABASE_PATH='./tasks.db'; python app.py`.

## Deploy to a Linux VPS
1. Provision an Ubuntu server and allow inbound TCP 22 and 5000 (or preferably 80/443 via a reverse proxy).
2. Install Docker Engine and the Docker Compose plugin.
3. Copy this project to the server (for example with `scp` or Git).
4. Create `.env` with a strong unique `SECRET_KEY`.
5. Run `docker compose up --build -d`.
6. Verify `http://SERVER_PUBLIC_IP:5000/health` returns `{"status":"ok","database":"connected"}`.

For public production use, put a TLS-enabled reverse proxy (Caddy or Nginx) in front of the app and expose only 80/443. Configure firewall rules, backups of the `task_data` volume, and a strong secret. Do not commit `.env`.

## Useful commands
- Logs: `docker compose logs -f`
- Status: `docker compose ps`
- Rebuild: `docker compose up --build -d`
- Restart: `docker compose restart`
- Backup volume: `docker run --rm -v task-manager_task_data:/data -v "$PWD":/backup alpine tar czf /backup/task-data-backup.tgz -C /data .`

## Project structure

```text
 task-manager/
 ├── app.py
 ├── requirements.txt
 ├── Dockerfile
 ├── compose.yaml
 ├── .env.example
 ├── templates/index.html
 └── static/style.css
```

## Scope note
This is a single shared task list without user accounts, matching the proposal's initial scope. Authentication and per-user task lists remain future enhancements.
