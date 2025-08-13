import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
# In production on Render, environment variables are set in the dashboard
load_dotenv()

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://tienda_user:tu_contraseña_segura_para_tienda@localhost:5432/tienda_db')

# Flask configuration
FLASK_ENV = os.getenv('FLASK_ENV', 'development')
SECRET_KEY = os.getenv('SECRET_KEY', 'fallback-secret-key-for-development-only')

# Production settings
if FLASK_ENV == 'production':
    DEBUG = False
else:
    DEBUG = True