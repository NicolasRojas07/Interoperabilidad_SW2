"""
Capa de Controladores - Rutas de Órdenes
Blueprint Flask para endpoints CRUD de órdenes de pago.

Endpoints:
    POST   /api/ordenes            → crear orden
    GET    /api/ordenes            → listar todas
    GET    /api/ordenes/<id>       → obtener una
    PATCH  /api/ordenes/<id>       → actualizar campos
    DELETE /api/ordenes/<id>       → eliminar
"""

from flask import Blueprint, request, jsonify, render_template
from app.services.orden_service import OrdenService

orden_bp = Blueprint('ordenes', __name__)
_orden_service = OrdenService()


@orden_bp.route('/')
def index():
    """Página principal — interfaz de usuario."""
    return render_template('index.html')


# ── CREATE ────────────────────────────────────────────────────────────────────

@orden_bp.route('/api/ordenes', methods=['POST'])
def crear_orden():
    """
    Crea una nueva orden de pago y la persiste en JSON.

    Body JSON:
        { "clienteId": "CLI-001", "monto": 150.00, "items": ["Prod A"] }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "El cuerpo de la solicitud debe ser JSON"}), 400

    resultado = _orden_service.crear_orden(
        cliente_id=data.get('clienteId', '').strip(),
        monto=data.get('monto'),
        items=data.get('items', []),
    )

    if 'error' in resultado:
        return jsonify(resultado), 400
    return jsonify(resultado), 201


# ── READ ──────────────────────────────────────────────────────────────────────

@orden_bp.route('/api/ordenes', methods=['GET'])
def listar_ordenes():
    """Retorna todas las órdenes persistidas (más recientes primero)."""
    resultado = _orden_service.listar_ordenes()
    if 'error' in resultado:
        return jsonify(resultado), 500
    return jsonify(resultado), 200


@orden_bp.route('/api/ordenes/<orden_id>', methods=['GET'])
def obtener_orden(orden_id: str):
    """Retorna una orden específica por su ID numérico."""
    resultado = _orden_service.obtener_orden(orden_id)
    if 'error' in resultado:
        return jsonify(resultado), 404
    return jsonify(resultado), 200


# ── UPDATE ────────────────────────────────────────────────────────────────────

@orden_bp.route('/api/ordenes/<orden_id>', methods=['PATCH'])
def actualizar_orden(orden_id: str):
    """
    Actualiza campos de una orden existente.
    Solo se permiten modificar: estado, items, cliente_id, monto.

    Body JSON (cualquier subconjunto de campos):
        { "estado": "cancelada" }
        { "items": ["Nuevo item"] }
        { "estado": "cancelada", "monto": 99.0 }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "El cuerpo de la solicitud debe ser JSON"}), 400

    resultado = _orden_service.actualizar_orden(orden_id, data)
    if 'error' in resultado:
        status = 404 if 'no encontrada' in resultado['error'] else 400
        return jsonify(resultado), status
    return jsonify(resultado), 200


# ── DELETE ────────────────────────────────────────────────────────────────────

@orden_bp.route('/api/ordenes/<orden_id>', methods=['DELETE'])
def eliminar_orden(orden_id: str):
    """Elimina permanentemente una orden del historial JSON."""
    resultado = _orden_service.eliminar_orden(orden_id)
    if 'error' in resultado:
        status = 404 if 'no encontrada' in resultado['error'] else 400
        return jsonify(resultado), status
    return jsonify(resultado), 200
