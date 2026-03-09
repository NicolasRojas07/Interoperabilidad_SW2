from typing import Dict, Any
from src.core.servicio_pago import ServicioPago
from src.providers.proveedor_externo_v2 import ProveedorExternoV2


class AdaptadorProveedorV2(ServicioPago):
    """
    Adaptador para el proveedor V2 con interfaz completamente diferente.
    
    DEMOSTRACIÓN CLAVE:
    - El proveedor V2 tiene una interfaz totalmente diferente a V1
    - El sistema principal NO necesita modificarse
    - Solo se crea un nuevo adaptador que implementa el mismo contrato
    """
    
    def __init__(self):
        self.proveedor = ProveedorExternoV2()
    
    def procesarPago(self, clienteId: str, monto: float) -> Dict[str, Any]:
        """
        Implementa el MISMO contrato interno, pero traduce al formato del proveedor V2.
        
        Traducción de parámetros:
            clienteId -> customerId
            monto -> totalAmount
            (agrega) currencyCode = "USD"
        
        Traducción de respuesta:
            success -> estado
            transactionId -> codigoAutorizacion
            (ignora) errorMessage, processedAt
        """
        # TRADUCCIÓN DE PARÁMETROS: Interno -> Externo V2
        resultado_externo = self.proveedor.processPayment(
            customerId=clienteId,    # clienteId -> customerId
            totalAmount=monto,       # monto -> totalAmount
            currencyCode="USD"       # parámetro adicional
        )
        
        # TRADUCCIÓN DE RESPUESTA: Externo V2 -> Interno
        return self._traducir_respuesta(resultado_externo)
    
    def _traducir_respuesta(self, respuesta_externa: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convierte la respuesta del proveedor V2 al formato interno estable.
        
        Mapeo:
            success: true -> estado: 'aprobado'
            success: false -> estado: 'rechazado'
            transactionId -> codigoAutorizacion
        """
        if respuesta_externa.get('success'):
            return {
                'estado': 'aprobado',
                'codigoAutorizacion': respuesta_externa.get('transactionId', '')
            }
        else:
            return {
                'estado': 'rechazado',
                'codigoAutorizacion': ''
            }
