```markdown
# 🛠️ Fase 2: Pasos Técnicos - Backend en Python + Flutter (PostgreSQL)

**Tecnologías usadas:**
- **Backend:** Python 3.10+, Flask, SQLAlchemy, PostgreSQL, Flask-CORS
- **Frontend:** Flutter 3.0+, Dart
- **Base de datos:** PostgreSQL 14+
- **Comunicación:** API REST con JSON

> ✅ **Ventajas de PostgreSQL:**
> - Transacciones atómicas (evita inconsistencias en stock)
> - Alto rendimiento incluso con miles de registros
> - Relaciones nativas y consultas complejas
> - Soporte para triggers y stored procedures
> - Totalmente gratuito y open-source

---

## 📋 Prerrequisitos
1. Tener instalado:
   - [Python 3.10+](https://www.python.org/downloads/)
   - [Flutter SDK](https://flutter.dev/docs/get-started/install)
   - [PostgreSQL 14+](https://www.postgresql.org/download/)
   - pgAdmin 4 (para administrar la base de datos)
2. Conocimientos básicos de:
   - SQL básico
   - Gestión de usuarios en PostgreSQL

---

## 🗄️ Paso 0: Configurar PostgreSQL (¡PRIMERO ESTO!)

### 0.1 Instalar y configurar PostgreSQL
**Windows/Mac:**
1. Descarga e instala desde [postgresql.org/download](https://www.postgresql.org/download/)
2. Durante la instalación:
   - **Contraseña principal:** `tu_contraseña_segura` (guárdala bien)
   - **Puerto:** 5432 (default)
   - **Locale:** Preferiblemente "Spanish" o tu idioma

**Linux (Ubuntu):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo -u postgres psql
```

### 0.2 Crear base de datos y usuario
1. Abre pgAdmin 4
2. Conéctate con el usuario `postgres` y la contraseña que definiste
3. **Crear nuevo usuario:**
   - Nombre: `tienda_user`
   - Contraseña: `tu_contraseña_segura_para_tienda`
   - Privilegios: 
     - ☑ Create DB
     - ☑ Can login

4. **Crear base de datos:**
   - Nombre: `tienda_db`
   - Owner: `tienda_user`
   - Encoding: UTF8

### 0.3 Configurar acceso remoto (opcional para producción)
1. Edita `pg_hba.conf` (ubicación varía por sistema):
   ```conf
   # IPv4 local connections:
   host    all             all             127.0.0.1/32            md5
   host    tienda_db       tienda_user     0.0.0.0/0               md5
   ```
2. Edita `postgresql.conf`:
   ```conf
   listen_addresses = '*'  # Escuchar en todas las interfaces
   ```

3. Reinicia PostgreSQL:
   ```bash
   sudo service postgresql restart  # Linux
   ```

---

## 🔧 Paso 1: Configurar el Backend en Python

### 1.1 Instalar dependencias
```bash
mkdir tienda_backend
cd tienda_backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate    # Windows
pip install flask flask-sqlalchemy flask-migrate flask-cors psycopg2-binary python-dotenv
```

### 1.2 Crear archivo de variables de entorno (`.env`)
```env
DATABASE_URL="postgresql://tienda_user:tu_contraseña_segura_para_tienda@localhost:5432/tienda_db"
FLASK_ENV="development"
```

### 1.3 Archivo principal del backend (`app.py`)
```python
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

# Más rutas (gastos, reportes)...

if __name__ == '__main__':
    app.run(debug=True)
```

### 1.4 Inicializar la base de datos
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

✅ **Verificación:**  
Abre pgAdmin y verifica que se hayan creado las tablas en `tienda_db`

---

## 📱 Paso 2: Configurar el Proyecto Flutter

### 2.1 Estructura del proyecto
```bash
flutter create tienda_app
cd tienda_app
```

### 2.2 Dependencias en `pubspec.yaml`
```yaml
dependencies:
  flutter:
    sdk: flutter
  http: ^1.1.0
  provider: ^6.0.5
  intl: ^0.18.1
  flutter_localizations:
    sdk: flutter
```

Ejecuta:
```bash
flutter pub get
```

---

## 💾 Paso 3: Conectar Flutter con la API de Python

### 3.1 Servicio de API (`lib/services/api_service.dart`)
```dart
import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:intl/intl.dart';

class ApiService {
  static const String baseUrl = 'http://192.168.1.100:5000'; // IP local de tu PC
  // Para emulator Android: 'http://10.0.2.2:5000'
  // Para dispositivo físico: 'http://<tu-ip-local>:5000'

  // Obtener productos
  static Future<List<dynamic>> getProductos() async {
    final response = await http.get(Uri.parse('$baseUrl/api/productos'));
    if (response.statusCode == 200) {
      return json.decode(response.body);
    } else {
      throw Exception('Error ${response.statusCode}: ${response.body}');
    }
  }

  // Registrar venta
  static Future<void> registrarVenta(List<Map<String, dynamic>> items) async {
    final fecha = DateFormat('yyyy-MM-dd').format(DateTime.now());
    final total = items.fold(0.0, (sum, item) => sum + (item['precio'] * item['cantidad']));
    
    final response = await http.post(
      Uri.parse('$baseUrl/api/ventas'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode({
        'fecha': fecha,
        'total': total,
        'productos': items.map((item) => {
          'id': item['id'],
          'cantidad': item['cantidad']
        }).toList()
      }),
    );
    
    if (response.statusCode != 201) {
      throw Exception('Error al registrar: ${response.body}');
    }
  }
}
```

---

## 🖼️ Paso 4: Pantalla de Productos (Adaptada para PostgreSQL)

### 4.1 Modelo de producto (`lib/models/producto.dart`)
```dart
class Producto {
  final int id;
  final String nombre;
  final double precio;
  final int stock;

  Producto({
    required this.id,
    required this.nombre,
    required this.precio,
    required this.stock,
  });

  factory Producto.fromJson(Map<String, dynamic> json) {
    return Producto(
      id: json['id'],
      nombre: json['nombre'],
      precio: json['precio']?.toDouble() ?? 0.0,
      stock: json['stock']?.toInt() ?? 0,
    );
  }
}
```

### 4.2 Pantalla de inventario (`lib/screens/inventario_screen.dart`)
```dart
import 'package:flutter/material.dart';
import '../../models/producto.dart';
import '../../services/api_service.dart';

class InventarioScreen extends StatefulWidget {
  @override
  _InventarioScreenState createState() => _InventarioScreenState();
}

class _InventarioScreenState extends State<InventarioScreen> {
  List<Producto> productos = [];
  bool isLoading = true;

  @override
  void initState() {
    super.initState();
    _cargarProductos();
  }

  Future<void> _cargarProductos() async {
    try {
      final data = await ApiService.getProductos();
      setState(() {
        productos = data.map((p) => Producto.fromJson(p)).toList();
        isLoading = false;
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e'))
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Inventario'),
        actions: [
          IconButton(
            icon: Icon(Icons.refresh),
            onPressed: _cargarProductos,
          )
        ],
      ),
      floatingActionButton: FloatingActionButton(
        child: Icon(Icons.add),
        onPressed: () => _mostrarFormularioProducto(context),
      ),
      body: isLoading 
        ? Center(child: CircularProgressIndicator())
        : productos.isEmpty
          ? Center(child: Text('No hay productos. Agrega uno nuevo.'))
          : ListView.builder(
              itemCount: productos.length,
              itemBuilder: (context, index) {
                final p = productos[index];
                return Dismissible(
                  key: Key(p.id.toString()),
                  background: Container(color: Colors.red),
                  onDismissed: (direction) {
                    setState(() {
                      productos.removeAt(index);
                    });
                  },
                  child: ListTile(
                    title: Text(p.nombre),
                    subtitle: Text('\$${p.precio.toStringAsFixed(2)} - Stock: ${p.stock}'),
                    trailing: IconButton(
                      icon: Icon(Icons.add_circle, color: Colors.green),
                      onPressed: () => _agregarAlCarrito(p),
                    ),
                  ),
                );
              },
            ),
    );
  }

  void _mostrarFormularioProducto(BuildContext context) {
    final nombreController = TextEditingController();
    final precioController = TextEditingController();
    final stockController = TextEditingController();

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Nuevo Producto'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: nombreController,
              decoration: InputDecoration(labelText: 'Nombre'),
            ),
            TextField(
              controller: precioController,
              keyboardType: TextInputType.number,
              decoration: InputDecoration(labelText: 'Precio'),
            ),
            TextField(
              controller: stockController,
              keyboardType: TextInputType.number,
              decoration: InputDecoration(labelText: 'Stock inicial'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: Navigator.of(context).pop,
            child: Text('Cancelar'),
          ),
          TextButton(
            onPressed: () {
              // Aquí iría la lógica para guardar en la API
              Navigator.of(context).pop();
            },
            child: Text('Guardar'),
          ),
        ],
      ),
    );
  }

  void _agregarAlCarrito(Producto producto) {
    // Implementar lógica de carrito (usando Provider)
    // Este método se llamaría desde la pantalla de ventas
  }
}
```

---

## 📊 Paso 5: Reportes Avanzados con PostgreSQL

### 5.1 Nueva ruta para reportes (`app.py`)
```python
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
```

### 5.2 Pantalla de reportes (`lib/screens/reportes_screen.dart`)
```dart
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';

class ReportesScreen extends StatefulWidget {
  @override
  _ReportesScreenState createState() => _ReportesScreenState();
}

class _ReportesScreenState extends State<ReportesScreen> {
  DateTime _mesSeleccionado = DateTime.now();
  Map<String, dynamic>? _reporte;

  @override
  void initState() {
    super.initState();
    _cargarReporte();
  }

  Future<void> _cargarReporte() async {
    final fecha = DateFormat('yyyy-MM').format(_mesSeleccionado);
    // Aquí iría la llamada a la API
    // final data = await ApiService.getReporte(fecha);
    
    setState(() {
      _reporte = {
        'ventas': 1500.50,
        'gastos': 850.25,
        'ganancia': 650.25
      };
    });
  }

  Future<void> _seleccionarMes() async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: _mesSeleccionado,
      firstDate: DateTime(2020),
      lastDate: DateTime(2030),
      initialDatePickerMode: DatePickerMode.year,
      builder: (context, child) {
        return Theme(
          data: ThemeData.dark(),
          child: child!,
        );
      }
    );
    
    if (picked != null && picked != _mesSeleccionado) {
      setState(() {
        _mesSeleccionado = picked;
      });
      _cargarReporte();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Reportes'),
        actions: [
          IconButton(
            icon: Icon(Icons.calendar_today),
            onPressed: _seleccionarMes,
          )
        ],
      ),
      body: _reporte == null
        ? Center(child: CircularProgressIndicator())
        : Padding(
            padding: EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Card(
                  child: Padding(
                    padding: EdgeInsets.all(16),
                    child: Column(
                      children: [
                        Text('Reporte para ${DateFormat('MMMM yyyy').format(_mesSeleccionado)}',
                          style: Theme.of(context).textTheme.headline6),
                        SizedBox(height: 20),
                        _buildReporteItem('Ventas', _reporte!['ventas'], Colors.blue),
                        _buildReporteItem('Gastos', _reporte!['gastos'], Colors.red),
                        _buildReporteItem('Ganancia Neta', _reporte!['ganancia'], Colors.green),
                      ],
                    ),
                  ),
                ),
                SizedBox(height: 20),
                ElevatedButton(
                  onPressed: () {
                    // Lógica para exportar a PDF
                  },
                  child: Text('Exportar a PDF'),
                  style: ElevatedButton.styleFrom(
                    padding: EdgeInsets.symmetric(vertical: 16),
                    backgroundColor: Colors.deepPurple,
                  ),
                )
              ],
            ),
          ),
    );
  }

  Widget _buildReporteItem(String titulo, double monto, Color color) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8.0),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(titulo, style: TextStyle(fontSize: 18)),
          Text('\$${monto.toStringAsFixed(2)}', 
            style: TextStyle(
              fontSize: 18, 
              fontWeight: FontWeight.bold,
              color: color
            )),
        ],
      ),
    );
  }
}
```

---

## 🧪 Paso 6: Probar la Integración Completa

### 6.1 Flujo de prueba
1. **Iniciar servicios:**
   ```bash
   # Terminal 1: Iniciar PostgreSQL (si no está corriendo)
   sudo service postgresql start  # Linux
   # o abre pgAdmin en Windows/Mac

   # Terminal 2: Backend
   cd tienda_backend
   source venv/bin/activate
   flask db upgrade
   python app.py

   # Terminal 3: Flutter
   cd tienda_app
   flutter run
   ```

2. **Pruebas críticas:**
   - **Creación de producto:**
     1. En la app Flutter, agrega un producto ("Café", $1.5, stock 50)
     2. Verifica en pgAdmin que se insertó en la tabla `producto`
   - **Venta con stock suficiente:**
     1. Vende 5 unidades de Café
     2. Verifica que el stock se actualice a 45
   - **Venta con stock insuficiente:**
     1. Intenta vender 100 unidades de Café
     2. Debe mostrar error "Stock insuficiente"
   - **Reporte de ganancias:**
     1. Ve a Reportes y verifica los cálculos

---

## 🔒 Paso 7: Configuración para Producción

### 7.1 Optimizar PostgreSQL
**Archivo `postgresql.conf` (ajustar según tu hardware):**
```conf
# Memoria
shared_buffers = 256MB
work_mem = 16MB
maintenance_work_mem = 128MB

# Rendimiento
synchronous_commit = off
wal_writer_delay = 10000ms
commit_delay = 10000

# Mantenimiento
autovacuum = on
autovacuum_vacuum_scale_factor = 0.1
autovacuum_analyze_scale_factor = 0.05
```

### 7.2 Variables de entorno para producción
```env
# .env.production
DATABASE_URL="postgresql://tienda_user:contraseña_segura@db.tu-dominio.com:5432/tienda_db"
FLASK_ENV="production"
SECRET_KEY="tu_clave_secreta_muy_larga_y_aleatoria"
```

### 7.3 Despliegue en Render.com (gratis para proyectos pequeños)
1. Crea cuenta en [Render.com](https://render.com)
2. Crea nuevo **Web Service** desde tu repositorio GitHub
3. Configuración:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Environment Variables:**
     - `DATABASE_URL` (obtenida de Render PostgreSQL)
     - `SECRET_KEY` (genera con `openssl rand -hex 32`)
4. Render creará automáticamente una base de datos PostgreSQL

### 7.4 Script de backup automático
```bash
#!/bin/bash
# backup_db.sh
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
PGPASSWORD="tu_contraseña" pg_dump -h localhost -U tienda_user tienda_db > "backups/tienda_$TIMESTAMP.sql"
find backups/ -type f -mtime +7 -delete  # Elimina backups de más de 7 días
```

Programa en crontab (Linux/Mac):
```bash
0 2 * * * /ruta/a/backup_db.sh  # Ejecuta a las 2 AM diariamente
```

---

## 📌 Checklist Final para Producción

1. [ ] **Variables de entorno protegidas:**
   - `.env` en `.gitignore`
   - Usar `dotenv` en producción

2. [ ] **Seguridad de PostgreSQL:**
   - Restringir acceso por IP
   - Usar SSL en conexiones
   - Crear usuario con permisos mínimos

3. [ ] **Monitoreo:**
   ```sql
   -- Consulta para monitorear conexiones
   SELECT * FROM pg_stat_activity;
   ```

4. [ ] **Migraciones en producción:**
   ```bash
   # Después de cambios en modelos
   flask db migrate -m "Nueva característica"
   flask db upgrade
   ```

5. [ ] **Optimización de consultas:**
   ```sql
   -- Índice para búsquedas frecuentes
   CREATE INDEX idx_ventas_fecha ON venta (fecha);
   ```

---

## 💡 Por qué PostgreSQL es la mejor opción

| Característica       | Notion/SQLite | **PostgreSQL** |
|----------------------|---------------|----------------|
| **Transacciones**    | ❌ Limitado   | ✅ Completo (ACID) |
| **Escalabilidad**    | ❌ 50 productos | ✅ Miles de productos |
| **Reportes**         | ❌ Básico     | ✅ Consultas complejas |
| **Backup automático**| ❌ Manual     | ✅ Automático |
| **Seguridad**        | ⚠️ Básica    | ✅ Avanzada (SSL, roles) |
| **Costo**            | ✅ Gratis     | ✅ Gratis (open-source) |

**👉 Conclusión:**  
PostgreSQL es la **elección profesional** para aplicaciones de control financiero.  
Es estable, seguro y escalable - perfecto para una pequeña tienda que quiere crecer.
```