"""
Capa de Controladores - Rutas de Proveedores
Blueprint Flask para endpoints de gestión de proveedores de pago.
"""

from flask import Blueprint, request, jsonify
from app.services.proveedor_service import ProveedorService

proveedor_bp = Blueprint('proveedores', __name__)
_proveedor_service = ProveedorService()


@proveedor_bp.route('/api/proveedores', methods=['GET'])
def listar_proveedores():
    """Retorna la lista de proveedores disponibles e indica cuál está activo."""
    proveedores = _proveedor_service.listar_proveedores()
    return jsonify({
        "proveedores": proveedores,
        "activo": _proveedor_service.obtener_proveedor_actual()
    }), 200


@proveedor_bp.route('/api/proveedores/cambiar', methods=['POST'])
def cambiar_proveedor():
    """
    Cambia el proveedor de pagos activo en tiempo de ejecución.

    Body JSON:
        { "proveedor": "v1" }   o   { "proveedor": "v2" }
    """
    data = request.get_json(silent=True)

    if not data or 'proveedor' not in data:
        return jsonify({"error": "Se requiere el campo 'proveedor' (v1 o v2)"}), 400

    resultado = _proveedor_service.cambiar_proveedor(data['proveedor'])

    if not resultado.get('exito'):
        return jsonify(resultado), 400

    return jsonify(resultado), 200
