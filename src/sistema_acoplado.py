from typing import Dict, Any, List
from src.providers.proveedor_externo_v1 import ProveedorExternoV1


class SistemaOrdenesAcoplado:
    """
    IMPLEMENTACIÓN INGENUA: Sistema acoplado directamente al proveedor.
    
    PROBLEMAS:
    1. Dependencia directa de la interfaz externa específica
    2. Usa nombres de parámetros del proveedor (user, amount)
    3. Conoce la estructura de respuesta del proveedor (resultCode, authId)
    4. Si el proveedor cambia, este código debe modificarse
    5. No puede cambiar de proveedor sin reescribir código
    
    Este es el PASO 1 del taller: demostrar el acoplamiento.
    """
    
    def __init__(self):
        # Acoplamiento: Conoce la clase específica del proveedor
        self.proveedor = ProveedorExternoV1()
        self.ordenes: List[Dict[str, Any]] = []
    
    def crear_orden(self, cliente_id: str, monto: float, items: List[str]) -> Dict[str, Any]:
        """
        Crea una orden llamando DIRECTAMENTE al proveedor externo.
        
        PROBLEMA: Este método conoce demasiado sobre el proveedor:
        - Sabe que el método se llama 'executeTransaction'
        - Sabe que los parámetros se llaman 'user' y 'amount'
        - Sabe que la respuesta tiene 'resultCode' y 'authId'
        """
        # Validaciones básicas
        if monto <= 0 or not items:
            return {'exito': False, 'mensaje': 'Datos inválidos'}
        
        # ACOPLAMIENTO DIRECTO: Llama al proveedor externo
        resultado = self.proveedor.executeTransaction(
            user=cliente_id,     # Usa nombres del proveedor
            amount=monto,
            currency="USD"
        )
        
        # ACOPLAMIENTO ESTRUCTURAL: Conoce la estructura de respuesta
        if resultado['resultCode'] != 200:
            return {
                'exito': False,
                'mensaje': 'Pago rechazado'
            }
        
        # Crear orden
        orden = {
            'id': len(self.ordenes) + 1,
            'cliente_id': cliente_id,
            'monto': monto,
            'items': items,
            'estado': 'confirmada',
            # ACOPLAMIENTO: Usa directamente el campo del proveedor
            'codigo_autorizacion': resultado['authId']
        }
        
        self.ordenes.append(orden)
        
        return {
            'exito': True,
            'mensaje': 'Orden creada exitosamente',
            'orden': orden
        }
    
    def obtener_ordenes(self) -> List[Dict[str, Any]]:
        """Retorna todas las órdenes"""
        return self.ordenes


# ANÁLISIS DE ACOPLAMIENTO (para el documento):
"""
Tipos de acoplamiento presentes:

1. ACOPLAMIENTO DE DATOS:
   - Usa estructura de datos específica del proveedor
   - Nombres de campos: user, amount, resultCode, authId

2. ACOPLAMIENTO DE CONTROL:
   - Lógica de decisión basada en valores específicos (resultCode == 200)

3. ACOPLAMIENTO ESTRUCTURAL:
   - Depende de la estructura exacta de la respuesta del proveedor
   - Accede directamente a campos: resultado['resultCode'], resultado['authId']

4. ACOPLAMIENTO DE IDENTIDAD:
   - Conoce el nombre exacto del método: executeTransaction
   - Importa directamente la clase: ProveedorExternoV1

IMPACTO DEL CAMBIO:
Si el proveedor cambia a V2:
- Hay que cambiar el nombre del método (processPayment)
- Hay que cambiar los nombres de parámetros (customerId, totalAmount)
- Hay que cambiar cómo se interpreta la respuesta (success vs resultCode)
- Hay que cambiar qué campo se usa (transactionId vs authId)

COSTO: Modificar TODO el código de integración.
"""
