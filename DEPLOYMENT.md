# Render.com deployment guide for Tienda Backend

This guide will help you deploy the Tienda backend application on Render.com.

## Prerequisites

1. Create an account at [Render.com](https://render.com)
2. Fork this repository to your GitHub account (if not already done)

## Deployment Steps

### 1. Create a New Web Service

1. Log into your Render dashboard
2. Click "New" and select "Web Service"
3. Connect your GitHub account and select this repository
4. Fill in the following settings:
   - Name: `tienda-backend` (or your preferred name)
   - Region: Choose the one closest to your users
   - Branch: `main` (or your preferred branch)
   - Runtime: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`

### 2. Configure Environment Variables

In the "Environment Variables" section, add the following variables:
- `DATABASE_URL`: Your PostgreSQL connection string (obtained from Render PostgreSQL or your own database)
- `SECRET_KEY`: A long random string for security (generate with `openssl rand -hex 32`)
- `FLASK_ENV`: `production`

### 3. Create a PostgreSQL Database (Optional)

Render offers integrated PostgreSQL databases:
1. In your Render dashboard, click "New" and select "PostgreSQL"
2. Choose a name (e.g., `tienda-db`)
3. Select the same region as your web service
4. After creation, copy the `External Database URL` 
5. Add this URL as the `DATABASE_URL` environment variable in your web service

### 4. Initialize Database Tables

After deployment, you'll need to run the database migrations. You can do this in two ways:

#### Option A: Manual migration (recommended for first deployment)
1. In your Render dashboard, go to your web service
2. Click on "Shell" in the bottom panel
3. Run: `flask db upgrade`

#### Option B: Automatic migration
The `render.yaml` file in this repository is configured to run migrations automatically during deployment.

### 5. Test Your Deployment

After deployment completes, visit your service URL (e.g., `https://your-service-name.onrender.com`)
You should see a JSON response: `{"message": "Tienda backend is running!"}`

## Environment Variables Reference

| Variable | Description | Example Value |
|----------|-------------|---------------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@host:port/db` |
| `SECRET_KEY` | Flask secret key for sessions | `a-long-random-string` |
| `FLASK_ENV` | Environment mode | `production` |

## Notes

1. Render automatically provides a `PORT` environment variable. The app is configured to use this.
2. The application will automatically bind to `0.0.0.0` for external access on Render.
3. Database migrations are automatically run during deployment thanks to the `render.yaml` configuration.
4. SSL is automatically provided by Render at your `.onrender.com` subdomain.