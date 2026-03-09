"""
Tests para demostrar el acoplamiento del sistema ingenuo.
Estos tests muestran que el sistema acoplado funciona,
pero también su fragilidad ante cambios.
"""
import unittest
from src.sistema_acoplado import SistemaOrdenesAcoplado


class TestSistemaAcoplado(unittest.TestCase):
    """
    PASO 1: Demostrar que el sistema acoplado funciona inicialmente.
    """
    
    def setUp(self):
        self.sistema = SistemaOrdenesAcoplado()
    
    def test_crear_orden_exitosa(self):
        """Prueba que se puede crear una orden exitosamente"""
        resultado = self.sistema.crear_orden(
            cliente_id="CLI001",
            monto=150.0,
            items=["Producto A", "Producto B"]
        )
        
        self.assertTrue(resultado['exito'])
        self.assertIn('orden', resultado)
        self.assertEqual(resultado['orden']['monto'], 150.0)
        self.assertEqual(resultado['orden']['cliente_id'], "CLI001")
        self.assertIn("AUTH-", resultado['orden']['codigo_autorizacion'])
    
    def test_pago_rechazado_monto_negativo(self):
        """Prueba que se rechaza un pago con monto inválido"""
        resultado = self.sistema.crear_orden(
            cliente_id="CLI002",
            monto=-50.0,
            items=["Item 1"]
        )
        
        self.assertFalse(resultado['exito'])
    
    def test_pago_rechazado_monto_excesivo(self):
        """Prueba que se rechaza un pago que excede el límite"""
        resultado = self.sistema.crear_orden(
            cliente_id="CLI003",
            monto=15000.0,
            items=["Item caro"]
        )
        
        self.assertFalse(resultado['exito'])
    
    def test_orden_sin_items(self):
        """Prueba que se rechaza una orden sin items"""
        resultado = self.sistema.crear_orden(
            cliente_id="CLI004",
            monto=100.0,
            items=[]
        )
        
        self.assertFalse(resultado['exito'])
    
    def test_multiples_ordenes(self):
        """Prueba que se pueden crear múltiples órdenes"""
        resultado1 = self.sistema.crear_orden("CLI001", 100.0, ["Item 1"])
        resultado2 = self.sistema.crear_orden("CLI002", 200.0, ["Item 2"])
        
        self.assertTrue(resultado1['exito'])
        self.assertTrue(resultado2['exito'])
        self.assertEqual(len(self.sistema.obtener_ordenes()), 2)


class TestImpactoCambio(unittest.TestCase):
    """
    PASO 2: Analizar el impacto de cambios en el proveedor.
    
    NOTA: Estos tests FALLARÍAN si cambiáramos al ProveedorV2
    porque el código está acoplado a la interfaz específica de V1.
    """
    
    def test_dependencia_executeTransaction(self):
        """
        Demuestra que el sistema depende del método 'executeTransaction'.
        Si el proveedor lo renombra a 'processPayment', el código se rompe.
        """
        sistema = SistemaOrdenesAcoplado()
        
        # Verificar que usa el método específico
        self.assertTrue(hasattr(sistema.proveedor, 'executeTransaction'))
        
        # Si el proveedor cambia el nombre del método, esto falla:
        # self.assertTrue(hasattr(sistema.proveedor, 'processPayment'))  # FALLARÍA
    
    def test_dependencia_resultCode(self):
        """
        Demuestra que el sistema depende del campo 'resultCode'.
        Si el proveedor lo cambia a 'success', el código se rompe.
        """
        sistema = SistemaOrdenesAcoplado()
        resultado = sistema.proveedor.executeTransaction("CLI001", 100.0)
        
        # El código actual espera 'resultCode'
        self.assertIn('resultCode', resultado)
        
        # Si el proveedor cambia a 'success', esto falla:
        # self.assertIn('success', resultado)  # FALLARÍA
    
    def test_dependencia_authId(self):
        """
        Demuestra que el sistema depende del campo 'authId'.
        Si el proveedor lo cambia a 'transactionId', el código se rompe.
        """
        sistema = SistemaOrdenesAcoplado()
        resultado = sistema.proveedor.executeTransaction("CLI001", 100.0)
        
        # El código actual espera 'authId'
        self.assertIn('authId', resultado)
        
        # Si el proveedor cambia a 'transactionId', esto falla:
        # self.assertIn('transactionId', resultado)  # FALLARÍA


if __name__ == '__main__':
    unittest.main()
