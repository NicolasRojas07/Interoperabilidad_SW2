"""
Capa de Servicios - Gestión de Órdenes
Orquesta la lógica de negocio entre las rutas y el dominio.
La persistencia se delega a json_store, que escribe en data/ordenes.json.
"""

import sys
import os
from typing import Dict, Any, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.core.sistema_ordenes import SistemaOrdenes
from app.services.proveedor_service import ProveedorService
from app.services import json_store as store


class OrdenService:
    """
    Servicio de órdenes con persistencia JSON.

    - crear_orden  : procesa el pago (dominio) y guarda en disco
    - listar_ordenes : lee desde disco (sobrevive reinicios del servidor)
    - obtener_orden  : lectura individual desde disco
    - actualizar_orden : PATCH parcial de campos permitidos
    - eliminar_orden   : DELETE por ID
    """

    def __init__(self):
        self._proveedor_service = ProveedorService()
        self._sistema_ordenes: Optional[SistemaOrdenes] = None
        self._proveedor_en_uso: str = None
        self._refrescar_sistema()

    def _refrescar_sistema(self):
        """Recrea SistemaOrdenes si el proveedor activo cambió."""
        proveedor_actual = self._proveedor_service.obtener_proveedor_actual()
        if proveedor_actual != self._proveedor_en_uso:
            adaptador = self._proveedor_service.obtener_adaptador()
            self._sistema_ordenes = SistemaOrdenes(adaptador)
            self._proveedor_en_uso = proveedor_actual

    # ── CREATE ────────────────────────────────────────────────────────────────

    def crear_orden(self, cliente_id: str, monto: float, items: list) -> Dict[str, Any]:
        """
        Crea una nueva orden de pago y la persiste en JSON.

        Flujo:
            1. Valida campos básicos
            2. Delega el procesamiento al dominio (SistemaOrdenes)
            3. Si el pago es aprobado, guarda la orden en data/ordenes.json
        """
        self._refrescar_sistema()

        if not cliente_id or not cliente_id.strip():
            return {"error": "El campo cliente_id es obligatorio"}
        if monto is None or monto <= 0:
            return {"error": "El monto debe ser mayor a 0"}
        if not items:
            return {"error": "La orden debe tener al menos un ítem"}

        try:
            resultado = self._sistema_ordenes.crear_orden(
                cliente_id=cliente_id.strip(),
                monto=float(monto),
                items=items
            )

            if resultado.get('exito') and resultado.get('orden'):
                # Persiste en JSON con el proveedor que procesó el pago
                orden_persistida = store.crear({
                    **resultado['orden'],
                    'proveedor': self._proveedor_en_uso,
                })
                resultado['orden'] = orden_persistida

            resultado['proveedor_usado'] = self._proveedor_en_uso
            return resultado

        except Exception as e:
            return {"error": f"Error al procesar la orden: {str(e)}"}

    # ── READ ──────────────────────────────────────────────────────────────────

    def listar_ordenes(self) -> Dict[str, Any]:
        """Retorna todas las órdenes desde disco (más recientes primero)."""
        self._refrescar_sistema()
        try:
            ordenes = store.listar()
            return {
                "ordenes": ordenes,
                "total": len(ordenes),
                "proveedor_activo": self._proveedor_en_uso,
            }
        except Exception as e:
            return {"error": f"Error al obtener órdenes: {str(e)}"}

    def obtener_orden(self, orden_id: str) -> Dict[str, Any]:
        """Retorna una orden específica por ID."""
        try:
            orden = store.obtener(int(orden_id))
            if orden is None:
                return {"error": f"Orden '{orden_id}' no encontrada"}
            return orden
        except ValueError:
            return {"error": "El ID debe ser un número entero"}
        except Exception as e:
            return {"error": f"Error al obtener la orden: {str(e)}"}

    # ── UPDATE ────────────────────────────────────────────────────────────────

    def actualizar_orden(self, orden_id: str, campos: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actualiza campos permitidos de una orden (estado, items, cliente_id, monto).
        Los campos id, codigo_autorizacion, proveedor y fecha son inmutables.
        """
        if not campos:
            return {"error": "No se enviaron campos para actualizar"}
        try:
            orden = store.actualizar(int(orden_id), campos)
            if orden is None:
                return {"error": f"Orden '{orden_id}' no encontrada"}
            return {"exito": True, "orden": orden}
        except ValueError:
            return {"error": "El ID debe ser un número entero"}
        except Exception as e:
            return {"error": f"Error al actualizar la orden: {str(e)}"}

    # ── DELETE ────────────────────────────────────────────────────────────────

    def eliminar_orden(self, orden_id: str) -> Dict[str, Any]:
        """Elimina permanentemente una orden del JSON."""
        try:
            eliminada = store.eliminar(int(orden_id))
            if not eliminada:
                return {"error": f"Orden '{orden_id}' no encontrada"}
            return {"exito": True, "mensaje": f"Orden {orden_id} eliminada"}
        except ValueError:
            return {"error": "El ID debe ser un número entero"}
        except Exception as e:
            return {"error": f"Error al eliminar la orden: {str(e)}"}
