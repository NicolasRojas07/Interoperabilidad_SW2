"""
Capa de Aplicación - Punto de entrada Flask
Arquitectura N-Capas:
    Capa 1 - Presentación:   templates/ + static/
    Capa 2 - Controladores:  routes/
    Capa 3 - Servicios:      services/
    Capa 4 - Dominio:        src/core/ + src/adapters/
    Capa 5 - Proveedores:    src/providers/
"""
import time
from flask import Flask

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'taller-interoperabilidad-2026'
    # Deshabilitar caché de archivos estáticos en desarrollo
    app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

    # Inyectar timestamp en templates para cache-busting
    @app.context_processor
    def inject_version():
        return {'v': int(time.time())}

    from app.routes.orden_routes import orden_bp
    from app.routes.proveedor_routes import proveedor_bp

    app.register_blueprint(orden_bp)
    app.register_blueprint(proveedor_bp)

    return app
