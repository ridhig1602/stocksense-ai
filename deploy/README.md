# Deployment preparation and boundaries

The supported, tested release is local: `npm run dev`. Production-mode frontend preview is `npm run build` followed by `npm run start --workspace @stocksense/web` with the API started separately using `npm run dev:api` (local reload server). Both documented commands bind loopback. There has been no public deployment, service purchase, billing change or private-data publication.

## Optional private containers (prepared, not runtime verified)

Two Dockerfiles and root `compose.yaml` provide a portable private preview. The API includes Linux OpenMP, locked Python dependencies, a non-root user and a persistent named volume; the frontend builds Next.js and starts it as the `node` user. The build context excludes local datasets, models, credentials, `.env` files, Git history and evidence artifacts.

With Docker installed and local ports 3000/8000 free:

```sh
docker compose config
docker compose up --build
```

Visit `http://127.0.0.1:3000`. Both published ports are explicitly bound to **127.0.0.1**. The Compose file deliberately uses `STOCKSENSE_ENVIRONMENT=local` only for this private loopback preview. API images used outside Compose default to `production`, which disables all data endpoints (503) unless `STOCKSENSE_ENABLE_DATA=true` is explicitly set. A 200 health response is infrastructure availability, not proof that data routes are enabled.

`docker compose down` preserves the named data volume. `docker compose down --volumes` permanently deletes it; use only if intentionally discarding data. Host Python startup uses root `data/`, a separate store. Never add either store, model blobs, actual uploaded business files or secrets to a public repository.

Docker Compose configuration validation passed (`docker compose config --quiet`). Image builds/container runtime and Linux dependency installation were not exercised and remain unverified. Native macOS startup, production frontend build and API workflows were verified. Container files are preparation, not a deployment-completion claim.

## Before any public hosting

- Current workspace keys are browser-local bearer secrets, **not authentication**. Anyone with a key can access that workspace. CORS is not authorization. Clearing browser storage loses access to its key.
- Keep the API private. Do not disable the production data-route guard or expose the local-mode Compose ports on public interfaces to make a hosted demo work.
- Public upload/data access requires an explicitly approved design for real identity/authorization or isolated disposable demo sessions, abuse/rate/resource controls, HTTPS, backups/retention/deletion, secret management and operational review. These are not implemented in this release.
- SQLite and raw originals/model blobs require a persistent private volume. Ephemeral/serverless disks can lose data; multiple replicas do not share local state safely. There is no distributed job queue or cross-process training lock.
- `NEXT_PUBLIC_API_URL` is a browser-visible **build-time** frontend setting. Changing a runtime variable alone does not rewrite an existing Next build. Use an approved HTTPS API origin and matching CORS allowlist if deployment is later authorized. `NEXT_PUBLIC_SITE_URL` controls social metadata. Never put credentials in public frontend variables.
- Fitted joblib blobs are internally generated and trusted locally. Never deserialize arbitrary uploaded models or restore untrusted database files.

## Beginner-friendly hosted demo

The repository includes `render.yaml` for the FastAPI service and `vercel.json` for the Next.js frontend. The intended free-tier setup is Render for the API and Vercel for the frontend. Render's free tier has temporary disk, so uploaded datasets and trained models can disappear after a restart; use the one-click synthetic demo for a portfolio link.

For Render, set `STOCKSENSE_CORS_ORIGINS` to the exact Vercel origin, such as `https://stocksense-ai.vercel.app` (no trailing slash). For Vercel, set `NEXT_PUBLIC_API_URL` to the deployed Render origin, such as `https://stocksense-api.onrender.com` (no trailing slash), then redeploy the frontend after changing it.

`STOCKSENSE_ENABLE_DATA=true` intentionally enables the demo's unauthenticated workspace data routes. Use this only with synthetic portfolio data. A real production deployment still requires authentication, abuse limits, persistent private storage, backups and deletion controls. No public deployment has been performed from this workspace.
