# Tienda Backend API

This is a Flask-based backend for a store management system with PostgreSQL database.

## Features

- Product management (CRUD operations)
- Sales registration with stock control
- Expense tracking
- Reporting features (sales, profits)
- RESTful API design

## Tech Stack

- Python 3.10+
- Flask
- SQLAlchemy ORM
- PostgreSQL
- Flask-Migrate for database migrations
- Flask-CORS for cross-origin requests

## Setup for Local Development

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables in a `.env` file:
   ```env
   DATABASE_URL=postgresql://tienda_user:your_password@localhost:5432/tienda_db
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-for-development
   ```

4. Initialize the database:
   ```bash
   flask db upgrade
   ```

5. Run the application:
   ```bash
   python app.py
   ```

The API will be available at `http://localhost:5000`.

## API Endpoints

### Products

- `GET /api/productos` - Get all products
- `POST /api/productos` - Create a new product

### Sales

- `POST /api/ventas` - Register a new sale

### Reports

- `GET /api/reportes/ventas` - Get sales report (optional date filters)
- `GET /api/reportes/ganancias` - Get profit report

## Database Models

1. **Producto** - Store products with name, price, and stock
2. **Venta** - Sales records with date and total amount
3. **VentaProducto** - Junction table for sales and products with quantities
4. **Gasto** - Expense tracking with description and amount

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions on deploying to Render.com.