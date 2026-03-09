"""
Tests del sistema desacoplado con patrón Adaptador.
Demuestran que el sistema puede funcionar con múltiples proveedores
sin modificar el código principal.
"""
import unittest
from src.core.sistema_ordenes import SistemaOrdenes
from src.adapters.adaptador_proveedor_v1 import AdaptadorProveedorV1
from src.adapters.adaptador_proveedor_v2 import AdaptadorProveedorV2


class TestAdaptadorProveedorV1(unittest.TestCase):
    """Pruebas del adaptador para proveedor V1"""
    
    def setUp(self):
        self.adaptador = AdaptadorProveedorV1()
    
    def test_pago_exitoso(self):
        """Prueba que el adaptador traduce correctamente un pago exitoso"""
        resultado = self.adaptador.procesarPago("CLI001", 100.0)
        
        self.assertEqual(resultado['estado'], 'aprobado')
        self.assertIn("AUTH-", resultado['codigoAutorizacion'])
    
    def test_pago_rechazado(self):
        """Prueba que el adaptador traduce correctamente un rechazo"""
        resultado = self.adaptador.procesarPago("CLI002", -50.0)
        
        self.assertEqual(resultado['estado'], 'rechazado')
        self.assertEqual(resultado['codigoAutorizacion'], '')


class TestAdaptadorProveedorV2(unittest.TestCase):
    """Pruebas del adaptador para proveedor V2"""
    
    def setUp(self):
        self.adaptador = AdaptadorProveedorV2()
    
    def test_pago_exitoso(self):
        """Prueba que el adaptador V2 traduce correctamente un pago exitoso"""
        resultado = self.adaptador.procesarPago("CLI001", 200.0)
        
        self.assertEqual(resultado['estado'], 'aprobado')
        self.assertIn("TXN-", resultado['codigoAutorizacion'])
    
    def test_pago_rechazado(self):
        """Prueba que el adaptador V2 traduce correctamente un rechazo"""
        resultado = self.adaptador.procesarPago("CLI002", -100.0)
        
        self.assertEqual(resultado['estado'], 'rechazado')


class TestSistemaConAdaptadores(unittest.TestCase):
    """
    PASO 5: Validación mediante pruebas automatizadas.
    Demuestra que el sistema funciona con ambos proveedores.
    """
    
    def test_sistema_con_proveedor_v1(self):
        """Prueba el sistema con proveedor V1"""
        adaptador = AdaptadorProveedorV1()
        sistema = SistemaOrdenes(adaptador)
        
        resultado = sistema.crear_orden(
            cliente_id="CLI001",
            monto=150.0,
            items=["Item 1", "Item 2"]
        )
        
        self.assertTrue(resultado['exito'])
        self.assertEqual(resultado['orden']['monto'], 150.0)
        self.assertIn("AUTH-", resultado['orden']['codigo_autorizacion'])
    
    def test_sistema_con_proveedor_v2(self):
        """
        PASO 6: Prueba el sistema con proveedor V2.
        CLAVE: El código del sistema NO cambió.
        """
        adaptador = AdaptadorProveedorV2()
        sistema = SistemaOrdenes(adaptador)
        
        resultado = sistema.crear_orden(
            cliente_id="CLI002",
            monto=250.0,
            items=["Item A", "Item B", "Item C"]
        )
        
        self.assertTrue(resultado['exito'])
        self.assertEqual(resultado['orden']['monto'], 250.0)
        self.assertIn("TXN-", resultado['orden']['codigo_autorizacion'])
    
    def test_cambio_proveedor_en_runtime(self):
        """
        Demuestra que se puede cambiar de proveedor en tiempo de ejecución
        sin modificar el sistema principal.
        """
        # Iniciar con proveedor V1
        adaptador_v1 = AdaptadorProveedorV1()
        sistema = SistemaOrdenes(adaptador_v1)
        
        resultado1 = sistema.crear_orden("CLI001", 100.0, ["Item 1"])
        self.assertTrue(resultado1['exito'])
        self.assertIn("AUTH-", resultado1['orden']['codigo_autorizacion'])
        
        # Cambiar a proveedor V2 (solo cambiar el adaptador)
        adaptador_v2 = AdaptadorProveedorV2()
        sistema.servicio_pago = adaptador_v2
        
        resultado2 = sistema.crear_orden("CLI002", 200.0, ["Item 2"])
        self.assertTrue(resultado2['exito'])
        self.assertIn("TXN-", resultado2['orden']['codigo_autorizacion'])
        
        # Verificar que ambas órdenes están registradas
        ordenes = sistema.obtener_ordenes()
        self.assertEqual(len(ordenes), 2)
    
    def test_consistencia_entre_proveedores(self):
        """
        Verifica que ambos proveedores manejan rechazos de forma consistente
        desde la perspectiva del sistema principal.
        """
        # Sistema con V1
        adaptador_v1 = AdaptadorProveedorV1()
        sistema_v1 = SistemaOrdenes(adaptador_v1)
        resultado_v1 = sistema_v1.crear_orden("CLI001", -50.0, ["Item"])
        
        # Sistema con V2
        adaptador_v2 = AdaptadorProveedorV2()
        sistema_v2 = SistemaOrdenes(adaptador_v2)
        resultado_v2 = sistema_v2.crear_orden("CLI002", -50.0, ["Item"])
        
        # Ambos deben rechazar de la misma manera
        self.assertFalse(resultado_v1['exito'])
        self.assertFalse(resultado_v2['exito'])
        self.assertIn('rechazado', resultado_v1['mensaje'])
        self.assertIn('rechazado', resultado_v2['mensaje'])
    
    def test_multiples_ordenes_con_ambos_proveedores(self):
        """
        Simula un escenario real donde se crean múltiples órdenes
        alternando entre proveedores.
        """
        adaptador_v1 = AdaptadorProveedorV1()
        adaptador_v2 = AdaptadorProveedorV2()
        sistema = SistemaOrdenes(adaptador_v1)
        
        # Orden 1 con V1
        r1 = sistema.crear_orden("CLI001", 100.0, ["A"])
        self.assertTrue(r1['exito'])
        
        # Orden 2 con V1
        r2 = sistema.crear_orden("CLI002", 200.0, ["B"])
        self.assertTrue(r2['exito'])
        
        # Cambiar a V2
        sistema.servicio_pago = adaptador_v2
        
        # Orden 3 con V2
        r3 = sistema.crear_orden("CLI003", 300.0, ["C"])
        self.assertTrue(r3['exito'])
        
        # Orden 4 con V2
        r4 = sistema.crear_orden("CLI004", 400.0, ["D"])
        self.assertTrue(r4['exito'])
        
        # Verificar que todas las órdenes están registradas
        self.assertEqual(len(sistema.obtener_ordenes()), 4)


class TestResilienciaAnteCAmbios(unittest.TestCase):
    """
    Pruebas que demuestran la resiliencia del sistema ante cambios.
    """
    
    def test_proveedor_v2_no_rompe_sistema(self):
        """
        Demuestra que aunque el proveedor V2 tiene una interfaz
        completamente diferente, el sistema principal sigue funcionando.
        """
        # El proveedor V2 usa métodos y campos diferentes
        adaptador_v2 = AdaptadorProveedorV2()
        sistema = SistemaOrdenes(adaptador_v2)
        
        # El sistema principal usa su contrato interno
        resultado = sistema.crear_orden("CLI001", 100.0, ["Item"])
        
        # Y funciona perfectamente
        self.assertTrue(resultado['exito'])
        self.assertEqual(resultado['orden']['estado'], 'confirmada')
    
    def test_sistema_no_conoce_proveedor(self):
        """
        Verifica que el sistema principal no tiene conocimiento
        de los proveedores específicos.
        """
        adaptador = AdaptadorProveedorV1()
        sistema = SistemaOrdenes(adaptador)
        
        # El sistema solo conoce el contrato ServicioPago
        self.assertTrue(hasattr(sistema.servicio_pago, 'procesarPago'))
        
        # No conoce métodos específicos de proveedores
        self.assertFalse(hasattr(sistema, 'executeTransaction'))
        self.assertFalse(hasattr(sistema, 'processPayment'))


if __name__ == '__main__':
    unittest.main()
