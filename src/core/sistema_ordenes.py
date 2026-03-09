from typing import Dict, Any, List
from src.core.servicio_pago import ServicioPago


class SistemaOrdenes:
    """
    Sistema principal que gestiona órdenes de compra.
    
    IMPORTANTE: Este sistema solo depende del contrato interno ServicioPago.
    NO tiene conocimiento de los proveedores externos específicos.
    """
    
    def __init__(self, servicio_pago: ServicioPago):
        """
        Inicializa el sistema con un servicio de pago.
        
        Args:
            servicio_pago: Implementación del contrato ServicioPago
        """
        self.servicio_pago = servicio_pago
        self.ordenes: List[Dict[str, Any]] = []
    
    def crear_orden(self, cliente_id: str, monto: float, items: List[str]) -> Dict[str, Any]:
        """
        Crea una orden y procesa el pago.
        
        Args:
            cliente_id: ID del cliente
            monto: Monto total de la orden
            items: Lista de items comprados
            
        Returns:
            dict: Información de la orden creada o error
        """
        # Validaciones básicas
        if monto <= 0:
            return {
                'exito': False,
                'mensaje': 'El monto debe ser mayor a cero',
                'orden': None
            }
        
        if not items:
            return {
                'exito': False,
                'mensaje': 'La orden debe tener al menos un item',
                'orden': None
            }
        
        # Procesar pago usando el contrato interno estable
        resultado_pago = self.servicio_pago.procesarPago(cliente_id, monto)
        
        # Verificar resultado del pago
        if resultado_pago['estado'] != 'aprobado':
            return {
                'exito': False,
                'mensaje': f"Pago {resultado_pago['estado']}",
                'orden': None,
                'detalles_pago': resultado_pago
            }
        
        # Crear la orden
        orden = {
            'id': len(self.ordenes) + 1,
            'cliente_id': cliente_id,
            'monto': monto,
            'items': items,
            'estado': 'confirmada',
            'codigo_autorizacion': resultado_pago['codigoAutorizacion']
        }
        
        self.ordenes.append(orden)
        
        return {
            'exito': True,
            'mensaje': 'Orden creada exitosamente',
            'orden': orden
        }
    
    def obtener_ordenes(self) -> List[Dict[str, Any]]:
        """Retorna todas las órdenes registradas"""
        return self.ordenes
    
    def obtener_orden(self, orden_id: int) -> Dict[str, Any] | None:
        """Retorna una orden específica por ID"""
        for orden in self.ordenes:
            if orden['id'] == orden_id:
                return orden
        return None
