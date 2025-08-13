from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# ======================
# MODELOS DE LA BASE DE DATOS
# ======================

class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    precio = db.Column(db.Numeric(10, 2), nullable=False)  # Precisión para dinero
    stock = db.Column(db.Integer, default=0)
    ventas = db.relationship('VentaProducto', back_populates='producto')

class Venta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    productos = db.relationship('VentaProducto', back_populates='venta')

class VentaProducto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(db.Integer, db.ForeignKey('venta.id'))
    producto_id = db.Column(db.Integer, db.ForeignKey('producto.id'))
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    
    venta = db.relationship('Venta', back_populates='productos')
    producto = db.relationship('Producto', back_populates='ventas')

class Gasto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    descripcion = db.Column(db.String(200), nullable=False)
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)

# ======================
# RUTAS DE LA API
# ======================

@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    productos = Producto.query.all()
    return jsonify([{
        'id': p.id,
        'nombre': p.nombre,
        'precio': float(p.precio),
        'stock': p.stock
    } for p in productos])

@app.route('/api/ventas', methods=['POST'])
def registrar_venta():
    data = request.json
    try:
        # Iniciar transacción
        db.session.begin()
        
        # Crear venta
        nueva_venta = Venta(
            fecha=datetime.strptime(data['fecha'], '%Y-%m-%d'),
            total=data['total']
        )
        db.session.add(nueva_venta)
        
        # Registrar productos y actualizar stock
        for item in data['productos']:
            producto = Producto.query.get(item['id'])
            if not producto or producto.stock < item['cantidad']:
                db.session.rollback()
                return jsonify({'error': f'Stock insuficiente para {producto.nombre}'}), 400
            
            # Registrar producto en venta
            venta_producto = VentaProducto(
                venta_id=nueva_venta.id,
                producto_id=producto.id,
                cantidad=item['cantidad'],
                precio_unitario=float(producto.precio)
            )
            db.session.add(venta_producto)
            
            # Actualizar stock
            producto.stock -= item['cantidad']
        
        db.session.commit()
        return jsonify({'mensaje': 'Venta registrada', 'id': nueva_venta.id}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@app.route('/api/reportes/ventas', methods=['GET'])
def reporte_ventas():
    """Obtiene ventas filtradas por fecha"""
    fecha_inicio = request.args.get('fecha_inicio')
    fecha_fin = request.args.get('fecha_fin')
    
    query = Venta.query
    
    if fecha_inicio:
        query = query.filter(Venta.fecha >= fecha_inicio)
    if fecha_fin:
        query = query.filter(Venta.fecha <= fecha_fin)
    
    ventas = query.all()
    
    return jsonify([{
        'id': v.id,
        'fecha': v.fecha.strftime('%Y-%m-%d'),
        'total': float(v.total),
        'productos': [{
            'nombre': vp.producto.nombre,
            'cantidad': vp.cantidad,
            'precio': float(vp.precio_unitario)
        } for vp in v.productos]
    } for v in ventas])

@app.route('/api/reportes/ganancias', methods=['GET'])
def reporte_ganancias():
    """Calcula ganancias netas"""
    fecha = request.args.get('fecha', datetime.utcnow().strftime('%Y-%m'))
    
    # Ventas del mes
    ventas = db.session.query(
        db.func.sum(Venta.total)
    ).filter(
        db.func.date_trunc('month', Venta.fecha) == fecha
    ).scalar() or 0
    
    # Gastos del mes
    gastos = db.session.query(
        db.func.sum(Gasto.monto)
    ).filter(
        db.func.date_trunc('month', Gasto.fecha) == fecha
    ).scalar() or 0
    
    ganancia = float(ventas) - float(gastos)
    
    return jsonify({
        'ventas': float(ventas),
        'gastos': float(gastos),
        'ganancia': ganancia
    })

# Health check endpoint for Koyeb
@app.route('/')
def home():
    return jsonify({"message": "Tienda backend is running!"})

if __name__ == '__main__':
    # Koyeb provides a PORT environment variable
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)