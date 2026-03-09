from typing import Dict, Any
from src.core.servicio_pago import ServicioPago
from src.providers.proveedor_externo_v1 import ProveedorExternoV1


class AdaptadorProveedorV1(ServicioPago):
    """
    Adaptador que traduce entre el contrato interno y el proveedor externo V1.
    
    RESPONSABILIDAD:
    - Encapsula todo el acoplamiento estructural al proveedor
    - Traduce parámetros del formato interno al formato externo
    - Convierte respuestas del formato externo al formato interno
    - Permite que el sistema principal permanezca estable
    """
    
    def __init__(self):
        self.proveedor = ProveedorExternoV1()
    
    def procesarPago(self, clienteId: str, monto: float) -> Dict[str, Any]:
        """
        Implementa el contrato interno traduciendo al formato del proveedor V1.
        
        Traducción de parámetros:
            clienteId -> user
            monto -> amount
            (agrega) currency = "USD"
        
        Traducción de respuesta:
            resultCode -> estado
            authId -> codigoAutorizacion
            (ignora) timestamp
        """
        # TRADUCCIÓN DE PARÁMETROS: Interno -> Externo
        resultado_externo = self.proveedor.executeTransaction(
            user=clienteId,          # clienteId -> user
            amount=monto,            # monto -> amount
            currency="USD"           # parámetro adicional requerido
        )
        
        # TRADUCCIÓN DE RESPUESTA: Externo -> Interno
        return self._traducir_respuesta(resultado_externo)
    
    def _traducir_respuesta(self, respuesta_externa: Dict[str, Any]) -> Dict[str, Any]:
        """
        Convierte la respuesta del proveedor V1 al formato interno estable.
        
        Mapeo:
            resultCode 200 -> estado: 'aprobado'
            resultCode 400 -> estado: 'rechazado'
            resultCode 500 -> estado: 'error'
            authId -> codigoAutorizacion
        """
        result_code = respuesta_externa.get('resultCode')
        
        if result_code == 200:
            return {
                'estado': 'aprobado',
                'codigoAutorizacion': respuesta_externa.get('authId', '')
            }
        elif result_code == 400:
            return {
                'estado': 'rechazado',
                'codigoAutorizacion': ''
            }
        else:  # 500 o cualquier otro código
            return {
                'estado': 'error',
                'codigoAutorizacion': ''
            }
