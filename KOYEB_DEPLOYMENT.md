# Koyeb Deployment Guide for Tienda Backend

This guide will help you deploy the Tienda backend application on Koyeb.

## Prerequisites

1. Create an account at [Koyeb.com](https://www.koyeb.com/)
2. Fork this repository to your GitHub account (if not already done)

## Deployment Steps

### 1. Create a New Web Service

1. Log into your Koyeb dashboard
2. Click "Create App" and select "Web Service"
3. Connect your GitHub account and select this repository
4. Fill in the following settings:
   - Name: `tienda-backend` (or your preferred name)
   - Regions: Choose one or multiple regions
   - Builder: Select "Buildpack"
   - Environment variables: Add the variables as described below

### 2. Configure Environment Variables

In the "Environment Variables" section, add the following variables:
- `DATABASE_URL`: Your PostgreSQL connection string (obtained from Koyeb PostgreSQL or your own database)
- `SECRET_KEY`: A long random string for security (generate with `openssl rand -hex 32`)
- `FLASK_ENV`: `production`

### 3. Create a PostgreSQL Database (Optional)

Koyeb offers integrated PostgreSQL databases:
1. In your Koyeb dashboard, click "Create App" and select "Database"
2. Choose PostgreSQL
3. Select a region
4. After creation, you'll get a connection string
5. Add this URL as the `DATABASE_URL` environment variable in your web service

### 4. Set Build and Run Commands

- Build Command: `pip install -r requirements.txt`
- Run Command: `gunicorn --bind 0.0.0.0:$PORT app:app`

Note: Koyeb automatically provides a `PORT` environment variable that the application will use.

### 5. Initialize Database Tables

After deployment, you'll need to run the database migrations. You can do this by accessing the app console in Koyeb:

1. In your Koyeb dashboard, go to your web service
2. Click on "Console"
3. Run: `flask db upgrade`

Alternatively, if you're using the `koyeb.yaml` file in this repository, migrations will run automatically during deployment.

### 6. Test Your Deployment

After deployment completes, visit your service URL (e.g., `https://your-service-name.koyeb.app`)
You should see a JSON response: `{"message": "Tienda backend is running!"}`

## Environment Variables Reference

| Variable | Description | Example Value |
|----------|-------------|---------------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@host:port/db` |
| `SECRET_KEY` | Flask secret key for sessions | `a-long-random-string` |
| `FLASK_ENV` | Environment mode | `production` |

## Notes

1. Koyeb automatically provides a `PORT` environment variable. The app is configured to use this.
2. The application will automatically bind to `0.0.0.0` for external access on Koyeb.
3. Database migrations are automatically run during deployment thanks to the `koyeb.yaml` configuration.
4. SSL is automatically provided by Koyeb at your `.koyeb.app` subdomain.