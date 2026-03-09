"""
Capa de Servicios - Gestión de Proveedores
Administra la selección del adaptador activo (patrón Adaptador).
"""

import sys
import os

# Ajuste de path para importar desde src/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.adapters.adaptador_proveedor_v1 import AdaptadorProveedorV1
from src.adapters.adaptador_proveedor_v2 import AdaptadorProveedorV2
from src.core.servicio_pago import ServicioPago


class ProveedorService:
    """
    Servicio singleton que gestiona el adaptador de pago activo.
    Permite cambiar dinámicamente entre proveedores en runtime.
    """

    _instancia = None
    _proveedor_actual: str = "v1"
    _adaptador_actual: ServicioPago = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializar()
        return cls._instancia

    def _inicializar(self):
        """Inicializa con el proveedor V1 por defecto."""
        self._proveedor_actual = "v1"
        self._adaptador_actual = AdaptadorProveedorV1()

    def obtener_adaptador(self) -> ServicioPago:
        """Retorna el adaptador activo."""
        return self._adaptador_actual

    def obtener_proveedor_actual(self) -> str:
        """Retorna el nombre del proveedor activo."""
        return self._proveedor_actual

    def cambiar_proveedor(self, nombre_proveedor: str) -> dict:
        """
        Cambia el proveedor activo en tiempo de ejecución.

        Args:
            nombre_proveedor: 'v1' o 'v2'

        Returns:
            dict con resultado del cambio
        """
        nombre_proveedor = nombre_proveedor.lower().strip()

        proveedores_disponibles = {
            "v1": {
                "clase": AdaptadorProveedorV1,
                "nombre": "Proveedor Externo V1",
                "descripcion": "executeTransaction(user, amount, currency)"
            },
            "v2": {
                "clase": AdaptadorProveedorV2,
                "nombre": "Proveedor Externo V2",
                "descripcion": "processPayment(customerId, totalAmount, currencyCode)"
            }
        }

        if nombre_proveedor not in proveedores_disponibles:
            return {
                "exito": False,
                "mensaje": f"Proveedor '{nombre_proveedor}' no válido. Opciones: v1, v2"
            }

        proveedor_anterior = self._proveedor_actual
        info = proveedores_disponibles[nombre_proveedor]

        self._adaptador_actual = info["clase"]()
        self._proveedor_actual = nombre_proveedor

        return {
            "exito": True,
            "mensaje": f"Proveedor cambiado exitosamente",
            "proveedor_anterior": proveedor_anterior,
            "proveedor_actual": nombre_proveedor,
            "nombre": info["nombre"],
            "descripcion": info["descripcion"]
        }

    def listar_proveedores(self) -> list:
        """Retorna la lista de todos los proveedores disponibles."""
        return [
            {
                "id": "v1",
                "nombre": "Proveedor Externo V1",
                "descripcion": "executeTransaction(user, amount, currency)",
                "activo": self._proveedor_actual == "v1"
            },
            {
                "id": "v2",
                "nombre": "Proveedor Externo V2",
                "descripcion": "processPayment(customerId, totalAmount, currencyCode)",
                "activo": self._proveedor_actual == "v2"
            }
        ]
