from abc import ABC, abstractmethod
from typing import Dict, Any


class ServicioPago(ABC):
    """
    Interfaz estable del contrato interno.
    Define el comportamiento esperado por el sistema principal.
    
    Este contrato NO debe cambiar aunque cambien los proveedores externos.
    """
    
    @abstractmethod
    def procesarPago(self, clienteId: str, monto: float) -> Dict[str, Any]:
        """
        Procesa un pago y retorna el resultado en formato estandarizado.
        
        Args:
            clienteId: Identificador único del cliente
            monto: Monto a cobrar en USD
            
        Returns:
            dict: {
                'estado': str,  # 'aprobado' | 'rechazado' | 'error'
                'codigoAutorizacion': str  # Código único de autorización
            }
        """
        pass
