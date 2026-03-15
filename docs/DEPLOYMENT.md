# Deployment Guide

## Frontend on Vercel

1. Connect your GitHub repo to Vercel
2. Set **Root Directory** to `frontend/`
3. Set **Build Command** to `npm run build`
4. Set **Output Directory** to `dist`
5. Add environment variable:
   - `VITE_API_BASE_URL` = your Render backend URL (e.g., `https://your-app.onrender.com`)
6. Deploy

The `vercel.json` file handles SPA routing rewrites.

## Backend on Render

1. Create a new **Web Service** on Render
2. Connect your GitHub repo
3. Set **Root Directory** to `backend/`
4. Set **Build Command** to `pip install -r requirements.txt`
5. Set **Start Command** to `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Add environment variables:
   - `DATABASE_URL` = your Postgres connection string
   - `CORS_ORIGINS` = your Vercel frontend URL (e.g., `https://your-app.vercel.app`)
   - `SECRET_KEY` = a strong random string
   - `ENVIRONMENT` = `production`

## Database

### Option 1: Supabase
1. Create a project at supabase.com
2. Go to Settings > Database > Connection string
3. Copy the `postgresql://` URI
4. Set as `DATABASE_URL` on Render

### Option 2: Neon
1. Create a project at neon.tech
2. Copy the connection string from the dashboard
3. Set as `DATABASE_URL` on Render

### Option 3: Render Postgres
1. Create a PostgreSQL instance on Render
2. Copy the Internal Database URL
3. Set as `DATABASE_URL` on your web service

## Running Migrations in Production

From a machine with access to the production database:

```bash
cd backend
DATABASE_URL="your-production-url" alembic upgrade head
```

Or generate a migration first:
```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

## CORS Configuration

- In development: `http://localhost:5173,http://localhost:3000`
- In production: set `CORS_ORIGINS` to your Vercel domain only
- Never use `*` in production

## Checklist

- [ ] Database provisioned and `DATABASE_URL` set
- [ ] Migrations run against production DB
- [ ] `CORS_ORIGINS` set to production frontend URL
- [ ] `SECRET_KEY` is a strong random value
- [ ] `ENVIRONMENT` is set to `production`
- [ ] Frontend `VITE_API_BASE_URL` points to backend
- [ ] No `.env` files committed to git
