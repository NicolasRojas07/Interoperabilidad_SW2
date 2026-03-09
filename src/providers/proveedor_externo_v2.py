from typing import Dict, Any
from datetime import datetime


class ProveedorExternoV2:
    """
    Proveedor externo de pagos - Versión 2
    
    CAMBIO SIMULADO: El proveedor modificó completamente su interfaz.
    - Cambiaron nombres de métodos
    - Cambiaron nombres de parámetros
    - Cambiaron estructura de respuesta
    
    Sin el adaptador, esto rompería nuestro sistema principal.
    """
    
    def processPayment(self, customerId: str, totalAmount: float, currencyCode: str = "USD") -> Dict[str, Any]:
        """
        Procesa un pago (interfaz modificada).
        
        Args:
            customerId: ID del cliente (antes era 'user')
            totalAmount: Monto total (antes era 'amount')
            currencyCode: Código de moneda (antes era 'currency')
            
        Returns:
            dict: {
                'success': bool,           # Antes era 'resultCode'
                'transactionId': str,      # Antes era 'authId'
                'errorMessage': str,       # Campo nuevo
                'processedAt': str         # Antes era 'timestamp'
            }
        """
        # Validaciones
        if totalAmount <= 0 or totalAmount > 10000:
            return {
                'success': False,
                'transactionId': '',
                'errorMessage': 'Invalid amount or exceeds limit',
                'processedAt': datetime.now().isoformat()
            }
        
        # Procesamiento exitoso
        return {
            'success': True,
            'transactionId': f'TXN-{customerId}-{int(datetime.now().timestamp())}',
            'errorMessage': '',
            'processedAt': datetime.now().isoformat()
        }
