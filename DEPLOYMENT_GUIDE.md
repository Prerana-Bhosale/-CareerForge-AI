# CareerForge AI — controlled demo deployment

## Important: deployment safety

This build adds a shared HTTP Basic access gate and configurable SQLite path. It does **not** add individual student accounts or isolate visitors' records. Everyone who signs in with the shared demo credentials uses the same profile, roadmap and assessment database. Use only fictional/sample data for the public build. Do not collect real student resumes, emails or other personal information.

The app is a functional prototype: career matching is weighted skill coverage, resume extraction is keyword-based, GitHub uses public repository metadata, and interview feedback is heuristic. It is not a validated placement predictor or a trained outcome-prediction model.

## What was changed

- Added Docker deployment support.
- Added a Render Blueprint (`render.yaml`) with a persistent disk for SQLite.
- Added `DB_PATH` so the database lives on the mounted disk.
- Added optional shared HTTP Basic authentication. In production (`APP_ENV=production`), the service fails closed with HTTP 503 if `APP_ACCESS_PASSWORD` is missing.
- Added `.gitignore` and `.dockerignore` to prevent secrets, local databases and virtual environments from being committed or copied into the image.

## Deploy on Render

A Render paid web service is required for the persistent disk. Render documents that service filesystems are otherwise ephemeral and persistent disks are available on paid web services. The disk-backed service runs as a single instance and deploys can cause a short interruption.

1. Create a **private** GitHub repository named `CareerForge-AI` (recommended).
2. Upload the contents of this folder to the repository root. Do not upload `.env`, any local database, or your `.venv`.
3. In Render, choose **New → Blueprint** and connect that GitHub repository.
4. Render detects `render.yaml`. Review the service and disk before applying.
5. When prompted, set `APP_ACCESS_PASSWORD` to a long, unique password. Do not share it publicly. `APP_ACCESS_USERNAME` is `demo`.
6. `GITHUB_TOKEN` is optional; leave it blank if you do not have a token. If supplied, use a fine-grained token with no repository permissions, only if GitHub's public-read API access is needed.
7. Apply the Blueprint and wait for the first deploy to finish.
8. Open the generated `https://...onrender.com` URL. The browser should request the shared demo username and password.
9. Verify `/api/health`, then test profile save, resume parsing with a dummy file, GitHub lookup, roadmap generation, interview feedback and Career Twin simulation.

## Render configuration

The Blueprint uses:
- Docker runtime and `PORT` supplied by Render.
- Singapore region.
- `APP_ENV=production`.
- `DB_PATH=/var/data/careerforge.db`.
- A 1 GB persistent disk mounted at `/var/data`.
- `APP_ACCESS_PASSWORD` as a secret prompt.

A persistent disk is a paid feature. Do not switch this configuration to a free service and assume SQLite records will persist. Without a persistent disk, use the deployment only as a disposable demonstration.

## Local test

From this folder in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:APP_ACCESS_PASSWORD = "local-demo-password"
$env:APP_ACCESS_USERNAME = "demo"
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. The browser will request Basic Auth credentials (`demo` / `local-demo-password`).

To run locally without the access gate, remove `APP_ACCESS_PASSWORD` from the current PowerShell session and restart the server.

## Known limitations — not solved by this deployment package

- No per-user authentication, authorization or data isolation.
- No real trained ML model or validated prediction.
- Shared SQLite is suitable only for a small controlled demo; it is not a production multi-user database.
- No formal privacy notice, consent workflow, audit trail, backup/restore procedure or data deletion interface.
- No automated test suite is included in the original project.
