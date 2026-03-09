from typing import Dict, Any
from datetime import datetime


class ProveedorExternoV1:
    """
    Proveedor externo de pagos - Versión 1
    
    PROBLEMA: Esta interfaz es incompatible con nuestro sistema interno.
    Los nombres de parámetros y estructura de respuesta son diferentes.
    """
    
    def executeTransaction(self, user: str, amount: float, currency: str = "USD") -> Dict[str, Any]:
        """
        Ejecuta una transacción de pago.
        
        Args:
            user: Identificador del usuario (no clienteId)
            amount: Monto a cobrar (no monto)
            currency: Moneda (parámetro adicional que no usamos)
            
        Returns:
            dict: {
                'resultCode': int,      # 200=éxito, 400=rechazo, 500=error
                'authId': str,          # No codigoAutorizacion
                'timestamp': str        # Campo adicional que no necesitamos
            }
        """
        # Simulación de lógica del proveedor
        if amount <= 0:
            return {
                'resultCode': 400,
                'authId': '',
                'timestamp': datetime.now().isoformat(),
                'errorMessage': 'Invalid amount'
            }
        
        if amount > 10000:
            return {
                'resultCode': 400,
                'authId': '',
                'timestamp': datetime.now().isoformat(),
                'errorMessage': 'Amount exceeds limit'
            }
        
        # Simulación de procesamiento exitoso
        return {
            'resultCode': 200,
            'authId': f'AUTH-{user}-{int(datetime.now().timestamp())}',
            'timestamp': datetime.now().isoformat()
        }
