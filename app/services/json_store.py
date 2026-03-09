"""
Repositorio JSON — Capa de Persistencia
========================================
Gestiona la lectura y escritura de órdenes en un archivo JSON local.
Expone operaciones CRUD completas de forma thread-safe.

Formato del archivo:
    {
        "ordenes": [ { id, cliente_id, monto, items, estado,
                       codigo_autorizacion, proveedor, fecha } ],
        "ultimo_id": <int>
    }
"""

import json
import os
import threading
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional


_BASE_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
_FILE = os.path.join(_BASE_DIR, 'ordenes.json')
_lock = threading.Lock()

_EMPTY = {"ordenes": [], "ultimo_id": 0}


# ── I/O bajo nivel ────────────────────────────────────────────────────────────

def _leer() -> Dict[str, Any]:
    """Carga el JSON desde disco. Crea el archivo si no existe."""
    os.makedirs(_BASE_DIR, exist_ok=True)
    if not os.path.exists(_FILE):
        _escribir(_EMPTY.copy())
        return _EMPTY.copy()
    with open(_FILE, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
            # Garantiza claves mínimas si el archivo fue editado a mano
            data.setdefault('ordenes', [])
            data.setdefault('ultimo_id', 0)
            return data
        except json.JSONDecodeError:
            _escribir(_EMPTY.copy())
            return _EMPTY.copy()


def _escribir(data: Dict[str, Any]) -> None:
    """Persiste el dict completo en disco con indentación legible."""
    os.makedirs(_BASE_DIR, exist_ok=True)
    with open(_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ── CRUD público ──────────────────────────────────────────────────────────────

def crear(orden_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Persiste una nueva orden. Asigna un ID autoincremental y timestamp.

    Args:
        orden_data: dict con cliente_id, monto, items, estado,
                    codigo_autorizacion y proveedor.

    Returns:
        La orden completa ya persistida (con id y fecha).
    """
    with _lock:
        data = _leer()
        nuevo_id = data['ultimo_id'] + 1

        orden = {
            'id': nuevo_id,
            'cliente_id': orden_data.get('cliente_id', ''),
            'monto': float(orden_data.get('monto', 0)),
            'items': orden_data.get('items', []),
            'estado': orden_data.get('estado', 'confirmada'),
            'codigo_autorizacion': orden_data.get('codigo_autorizacion', ''),
            'proveedor': orden_data.get('proveedor', ''),
            'fecha': datetime.now(timezone.utc).isoformat(),
        }

        data['ordenes'].append(orden)
        data['ultimo_id'] = nuevo_id
        _escribir(data)
        return orden


def listar() -> List[Dict[str, Any]]:
    """Retorna todas las órdenes persistidas, de más reciente a más antigua."""
    with _lock:
        data = _leer()
        return list(reversed(data['ordenes']))


def obtener(orden_id: int) -> Optional[Dict[str, Any]]:
    """Retorna la orden con el ID dado, o None si no existe."""
    with _lock:
        data = _leer()
        for o in data['ordenes']:
            if o['id'] == orden_id:
                return o
        return None


def actualizar(orden_id: int, campos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Actualiza campos permitidos de una orden existente.

    Campos modificables: estado, items, cliente_id, monto.
    Campos inmutables:   id, codigo_autorizacion, proveedor, fecha.

    Returns:
        La orden actualizada, o None si no existe.
    """
    INMUTABLES = {'id', 'codigo_autorizacion', 'proveedor', 'fecha'}

    with _lock:
        data = _leer()
        for i, o in enumerate(data['ordenes']):
            if o['id'] == orden_id:
                for k, v in campos.items():
                    if k not in INMUTABLES:
                        data['ordenes'][i][k] = v
                data['ordenes'][i]['fecha_modificacion'] = (
                    datetime.now(timezone.utc).isoformat()
                )
                _escribir(data)
                return data['ordenes'][i]
        return None


def eliminar(orden_id: int) -> bool:
    """
    Elimina la orden con el ID dado.

    Returns:
        True si fue eliminada, False si no existía.
    """
    with _lock:
        data = _leer()
        original = len(data['ordenes'])
        data['ordenes'] = [o for o in data['ordenes'] if o['id'] != orden_id]
        if len(data['ordenes']) < original:
            _escribir(data)
            return True
        return False


def limpiar_todo() -> None:
    """Elimina todas las órdenes y reinicia el contador de IDs."""
    with _lock:
        _escribir(_EMPTY.copy())
