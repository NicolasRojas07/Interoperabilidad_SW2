"""
=============================================================================
TALLER INTEROPERABILIDAD — Suite de pruebas de requisitos
=============================================================================

Verifica que el sistema cumple con los requisitos de interoperabilidad
mediante el patrón Adaptador (GoF).

Estructura de requisitos probados
──────────────────────────────────
REQ-01  La interfaz ServicioPago es abstracta e inmutable
REQ-02  Los adaptadores implementan el contrato sin exponer internos
REQ-03  V1 y V2 tienen interfaces externas incompatibles entre sí
REQ-04  El SistemaOrdenes NO conoce proveedores específicos
REQ-05  La traducción de parámetros es correcta en ambos adaptadores
REQ-06  La traducción de respuestas normaliza al formato interno
REQ-07  El cambio de proveedor en runtime no afecta el historial
REQ-08  Ambos proveedores manejan rechazos de forma consistente
REQ-09  El sistema acoplado sería frágil ante cambios de proveedor
REQ-10  La inyección de dependencias permite múltiples proveedores
"""

import unittest
from unittest.mock import MagicMock, patch
from abc import ABC

from src.core.servicio_pago import ServicioPago
from src.core.sistema_ordenes import SistemaOrdenes
from src.adapters.adaptador_proveedor_v1 import AdaptadorProveedorV1
from src.adapters.adaptador_proveedor_v2 import AdaptadorProveedorV2
from src.providers.proveedor_externo_v1 import ProveedorExternoV1
from src.providers.proveedor_externo_v2 import ProveedorExternoV2
from src.sistema_acoplado import SistemaOrdenesAcoplado


# ══════════════════════════════════════════════════════════════════════════════
# REQ-01 — La interfaz ServicioPago es abstracta e inmutable
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ01_InterfazAbstracta(unittest.TestCase):
    """
    REQ-01: ServicioPago define un contrato abstracto que no puede instanciarse
    directamente, garantizando que cualquier proveedor implemente el método
    procesarPago con la firma exacta.
    """

    def test_servicio_pago_es_clase_abstracta(self):
        """ServicioPago debe ser subclase de ABC"""
        self.assertTrue(issubclass(ServicioPago, ABC),
                        "ServicioPago debe heredar de ABC")

    def test_no_se_puede_instanciar_directamente(self):
        """No debe ser posible instanciar ServicioPago directamente"""
        with self.assertRaises(TypeError):
            ServicioPago()  # type: ignore

    def test_metodo_procesarPago_es_abstracto(self):
        """procesarPago debe estar declarado como método abstracto"""
        self.assertIn('procesarPago', ServicioPago.__abstractmethods__)

    def test_subclase_sin_implementacion_no_instanciable(self):
        """Una subclase que no implemente procesarPago tampoco instancia"""
        class Incompleto(ServicioPago):
            pass  # no implementa procesarPago

        with self.assertRaises(TypeError):
            Incompleto()  # type: ignore

    def test_subclase_con_implementacion_instanciable(self):
        """Una subclase que sí implemente procesarPago debe instanciar"""
        class Completo(ServicioPago):
            def procesarPago(self, clienteId, monto):
                return {'estado': 'aprobado', 'codigoAutorizacion': 'X'}

        obj = Completo()
        self.assertIsNotNone(obj)


# ══════════════════════════════════════════════════════════════════════════════
# REQ-02 — Adaptadores implementan el contrato
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ02_AdaptadoresImplementanContrato(unittest.TestCase):
    """
    REQ-02: Ambos adaptadores implementan ServicioPago y su método procesarPago
    retorna siempre el formato normalizado {estado, codigoAutorizacion}.
    """

    def test_adaptador_v1_es_servicio_pago(self):
        self.assertIsInstance(AdaptadorProveedorV1(), ServicioPago)

    def test_adaptador_v2_es_servicio_pago(self):
        self.assertIsInstance(AdaptadorProveedorV2(), ServicioPago)

    def test_v1_retorna_formato_normalizado_exito(self):
        resultado = AdaptadorProveedorV1().procesarPago("CLI001", 100.0)
        self.assertIn('estado', resultado)
        self.assertIn('codigoAutorizacion', resultado)

    def test_v1_retorna_formato_normalizado_rechazo(self):
        resultado = AdaptadorProveedorV1().procesarPago("CLI001", -50.0)
        self.assertIn('estado', resultado)
        self.assertIn('codigoAutorizacion', resultado)

    def test_v2_retorna_formato_normalizado_exito(self):
        resultado = AdaptadorProveedorV2().procesarPago("CLI001", 100.0)
        self.assertIn('estado', resultado)
        self.assertIn('codigoAutorizacion', resultado)

    def test_v2_retorna_formato_normalizado_rechazo(self):
        resultado = AdaptadorProveedorV2().procesarPago("CLI001", -50.0)
        self.assertIn('estado', resultado)
        self.assertIn('codigoAutorizacion', resultado)

    def test_estado_solo_valores_validos(self):
        """El campo 'estado' solo puede ser 'aprobado', 'rechazado' o 'error'"""
        valores_validos = {'aprobado', 'rechazado', 'error'}
        casos = [
            AdaptadorProveedorV1().procesarPago("C1", 100.0),
            AdaptadorProveedorV1().procesarPago("C1", -10.0),
            AdaptadorProveedorV2().procesarPago("C2", 200.0),
            AdaptadorProveedorV2().procesarPago("C2", -10.0),
        ]
        for r in casos:
            self.assertIn(r['estado'], valores_validos,
                          f"Estado inesperado: {r['estado']}")


# ══════════════════════════════════════════════════════════════════════════════
# REQ-03 — V1 y V2 tienen interfaces incompatibles
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ03_InterfacesExternasIncompatibles(unittest.TestCase):
    """
    REQ-03: Los proveedores externos tienen métodos y esquemas de respuesta
    completamente distintos, demostrando la necesidad del adaptador.
    """

    def setUp(self):
        self.v1 = ProveedorExternoV1()
        self.v2 = ProveedorExternoV2()

    def test_v1_metodo_executeTransaction_existe(self):
        self.assertTrue(hasattr(self.v1, 'executeTransaction'))

    def test_v2_metodo_processPayment_existe(self):
        self.assertTrue(hasattr(self.v2, 'processPayment'))

    def test_v1_no_tiene_processPayment(self):
        """V1 NO tiene el método del V2"""
        self.assertFalse(hasattr(self.v1, 'processPayment'))

    def test_v2_no_tiene_executeTransaction(self):
        """V2 NO tiene el método del V1"""
        self.assertFalse(hasattr(self.v2, 'executeTransaction'))

    def test_v1_respuesta_usa_resultCode(self):
        r = self.v1.executeTransaction("CLI", 100.0)
        self.assertIn('resultCode', r)
        self.assertIn('authId', r)
        self.assertNotIn('success', r)

    def test_v2_respuesta_usa_success(self):
        r = self.v2.processPayment("CLI", 100.0)
        self.assertIn('success', r)
        self.assertIn('transactionId', r)
        self.assertNotIn('resultCode', r)

    def test_v1_y_v2_son_incompatibles_entre_si(self):
        """
        Si intentáramos usar V2 donde se espera V1, fallaría porque los
        campos de respuesta son distintos.
        """
        r_v1 = self.v1.executeTransaction("C", 50.0)
        r_v2 = self.v2.processPayment("C", 50.0)
        # V1 usa resultCode (int), V2 usa success (bool)
        self.assertIsInstance(r_v1['resultCode'], int)
        self.assertIsInstance(r_v2['success'], bool)
        # authId vs transactionId — campos con significado equivalente pero nombre diferente
        self.assertNotEqual(
            list(r_v1.keys()), list(r_v2.keys()),
            "Los esquemas de V1 y V2 deben ser diferentes"
        )


# ══════════════════════════════════════════════════════════════════════════════
# REQ-04 — SistemaOrdenes NO conoce proveedores específicos
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ04_SistemaDesacoplado(unittest.TestCase):
    """
    REQ-04: SistemaOrdenes depende SOLO de ServicioPago. No debe importar,
    instanciar ni referenciar ningún proveedor concreto.
    """

    def test_sistema_no_tiene_atributo_de_proveedor_especifico(self):
        adaptador = AdaptadorProveedorV1()
        sistema = SistemaOrdenes(adaptador)
        self.assertFalse(hasattr(sistema, 'executeTransaction'))
        self.assertFalse(hasattr(sistema, 'processPayment'))
        self.assertFalse(hasattr(sistema, 'proveedor_v1'))
        self.assertFalse(hasattr(sistema, 'proveedor_v2'))

    def test_sistema_acepta_cualquier_implementacion_del_contrato(self):
        """
        SistemaOrdenes debe funcionar con CUALQUIER ServicioPago,
        incluso uno mock que no es V1 ni V2.
        """
        mock_servicio = MagicMock(spec=ServicioPago)
        mock_servicio.procesarPago.return_value = {
            'estado': 'aprobado',
            'codigoAutorizacion': 'MOCK-AUTH-999'
        }
        sistema = SistemaOrdenes(mock_servicio)
        resultado = sistema.crear_orden("CLI-MOCK", 99.0, ["ItemX"])

        self.assertTrue(resultado['exito'])
        self.assertEqual(resultado['orden']['codigo_autorizacion'], 'MOCK-AUTH-999')
        mock_servicio.procesarPago.assert_called_once_with("CLI-MOCK", 99.0)

    def test_sistema_no_importa_proveedores_directamente(self):
        """
        El módulo sistema_ordenes no debe tener dependencias directas
        de los módulos de proveedores externos.
        """
        import src.core.sistema_ordenes as mod
        source = mod.__file__
        with open(source, encoding='utf-8') as f:
            contenido = f.read()
        self.assertNotIn('proveedor_externo_v1', contenido)
        self.assertNotIn('proveedor_externo_v2', contenido)
        self.assertNotIn('ProveedorExterno', contenido)


# ══════════════════════════════════════════════════════════════════════════════
# REQ-05 — Traducción de parámetros
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ05_TraduccionParametros(unittest.TestCase):
    """
    REQ-05: Cada adaptador debe traducir correctamente los parámetros del
    contrato interno (clienteId, monto) al formato externo del proveedor.
    """

    def test_v1_traduce_clienteId_a_user(self):
        """AdaptadorV1 debe pasar clienteId como 'user' al proveedor"""
        proveedor_mock = MagicMock()
        proveedor_mock.executeTransaction.return_value = {
            'resultCode': 200, 'authId': 'AUTH-X', 'timestamp': 'ts'
        }
        adaptador = AdaptadorProveedorV1()
        adaptador.proveedor = proveedor_mock

        adaptador.procesarPago("CLI-TEST", 50.0)

        proveedor_mock.executeTransaction.assert_called_once_with(
            user="CLI-TEST", amount=50.0, currency="USD"
        )

    def test_v2_traduce_clienteId_a_customerId(self):
        """AdaptadorV2 debe pasar clienteId como 'customerId' al proveedor"""
        proveedor_mock = MagicMock()
        proveedor_mock.processPayment.return_value = {
            'success': True, 'transactionId': 'TXN-X', 'errorMessage': '', 'processedAt': 'ts'
        }
        adaptador = AdaptadorProveedorV2()
        adaptador.proveedor = proveedor_mock

        adaptador.procesarPago("CLI-TEST", 75.0)

        proveedor_mock.processPayment.assert_called_once_with(
            customerId="CLI-TEST", totalAmount=75.0, currencyCode="USD"
        )

    def test_v1_incluye_currency_USD(self):
        """V1 siempre incluye currency='USD' aunque el contrato no lo pida"""
        proveedor_mock = MagicMock()
        proveedor_mock.executeTransaction.return_value = {
            'resultCode': 200, 'authId': 'A', 'timestamp': 't'
        }
        adaptador = AdaptadorProveedorV1()
        adaptador.proveedor = proveedor_mock
        adaptador.procesarPago("C", 10.0)
        _, kwargs = proveedor_mock.executeTransaction.call_args
        self.assertEqual(kwargs.get('currency'), 'USD')

    def test_v2_incluye_currencyCode_USD(self):
        """V2 siempre incluye currencyCode='USD'"""
        proveedor_mock = MagicMock()
        proveedor_mock.processPayment.return_value = {
            'success': True, 'transactionId': 'T', 'errorMessage': '', 'processedAt': 'p'
        }
        adaptador = AdaptadorProveedorV2()
        adaptador.proveedor = proveedor_mock
        adaptador.procesarPago("C", 10.0)
        _, kwargs = proveedor_mock.processPayment.call_args
        self.assertEqual(kwargs.get('currencyCode'), 'USD')


# ══════════════════════════════════════════════════════════════════════════════
# REQ-06 — Traducción de respuestas al formato interno
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ06_TraduccionRespuestas(unittest.TestCase):
    """
    REQ-06: Cada adaptador normaliza la respuesta externa al formato interno
    {estado: 'aprobado'|'rechazado'|'error', codigoAutorizacion: str}.
    """

    def test_v1_resultCode_200_a_aprobado(self):
        adaptador = AdaptadorProveedorV1()
        r = adaptador._traducir_respuesta({'resultCode': 200, 'authId': 'AUTH-1'})
        self.assertEqual(r['estado'], 'aprobado')
        self.assertEqual(r['codigoAutorizacion'], 'AUTH-1')

    def test_v1_resultCode_400_a_rechazado(self):
        adaptador = AdaptadorProveedorV1()
        r = adaptador._traducir_respuesta({'resultCode': 400, 'authId': ''})
        self.assertEqual(r['estado'], 'rechazado')

    def test_v1_resultCode_500_a_error(self):
        adaptador = AdaptadorProveedorV1()
        r = adaptador._traducir_respuesta({'resultCode': 500, 'authId': ''})
        self.assertEqual(r['estado'], 'error')

    def test_v1_ignora_timestamp(self):
        """El timestamp del proveedor no debe aparecer en la respuesta interna"""
        adaptador = AdaptadorProveedorV1()
        r = adaptador._traducir_respuesta({
            'resultCode': 200, 'authId': 'A', 'timestamp': '2025-01-01'
        })
        self.assertNotIn('timestamp', r)

    def test_v2_success_true_a_aprobado(self):
        adaptador = AdaptadorProveedorV2()
        r = adaptador._traducir_respuesta({'success': True, 'transactionId': 'TXN-99'})
        self.assertEqual(r['estado'], 'aprobado')
        self.assertEqual(r['codigoAutorizacion'], 'TXN-99')

    def test_v2_success_false_a_rechazado(self):
        adaptador = AdaptadorProveedorV2()
        r = adaptador._traducir_respuesta({'success': False, 'transactionId': ''})
        self.assertEqual(r['estado'], 'rechazado')

    def test_v2_ignora_processedAt(self):
        """processedAt del proveedor no debe aparecer en respuesta interna"""
        adaptador = AdaptadorProveedorV2()
        r = adaptador._traducir_respuesta({
            'success': True, 'transactionId': 'T', 'processedAt': '2025-01-01'
        })
        self.assertNotIn('processedAt', r)

    def test_ambos_adaptan_authId_y_transactionId_al_mismo_campo(self):
        """
        authId (V1) y transactionId (V2) deben ambos mapearse a
        'codigoAutorizacion' en el formato interno.
        """
        a1 = AdaptadorProveedorV1()
        a2 = AdaptadorProveedorV2()
        r1 = a1._traducir_respuesta({'resultCode': 200, 'authId': 'AUTH-A'})
        r2 = a2._traducir_respuesta({'success': True, 'transactionId': 'TXN-B'})
        self.assertIn('codigoAutorizacion', r1)
        self.assertIn('codigoAutorizacion', r2)
        self.assertEqual(r1['codigoAutorizacion'], 'AUTH-A')
        self.assertEqual(r2['codigoAutorizacion'], 'TXN-B')


# ══════════════════════════════════════════════════════════════════════════════
# REQ-07 — Cambio de proveedor en runtime sin perder historial
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ07_CambioRuntimeSinPerderHistorial(unittest.TestCase):
    """
    REQ-07: Cambiar el adaptador en tiempo de ejecución no debe borrar
    ni corromper las órdenes ya registradas en el sistema.
    """

    def test_ordenes_previas_persisten_al_cambiar_proveedor(self):
        sistema = SistemaOrdenes(AdaptadorProveedorV1())

        r1 = sistema.crear_orden("C1", 100.0, ["A"])
        r2 = sistema.crear_orden("C2", 200.0, ["B"])
        self.assertTrue(r1['exito'])
        self.assertTrue(r2['exito'])

        # Cambio en runtime
        sistema.servicio_pago = AdaptadorProveedorV2()

        r3 = sistema.crear_orden("C3", 300.0, ["C"])
        self.assertTrue(r3['exito'])

        ordenes = sistema.obtener_ordenes()
        self.assertEqual(len(ordenes), 3)

    def test_ordenes_v1_y_v2_coexisten_en_historial(self):
        sistema = SistemaOrdenes(AdaptadorProveedorV1())
        sistema.crear_orden("C1", 100.0, ["X"])

        sistema.servicio_pago = AdaptadorProveedorV2()
        sistema.crear_orden("C2", 200.0, ["Y"])

        ordenes = sistema.obtener_ordenes()
        auth_codes = [o['codigo_autorizacion'] for o in ordenes]

        # Una tiene AUTH- (V1) y la otra TXN- (V2)
        tiene_v1 = any('AUTH-' in a for a in auth_codes)
        tiene_v2 = any('TXN-' in a for a in auth_codes)
        self.assertTrue(tiene_v1, "Debe haber una orden de V1 en el historial")
        self.assertTrue(tiene_v2, "Debe haber una orden de V2 en el historial")

    def test_ids_de_ordenes_son_consecutivos_sin_importar_proveedor(self):
        sistema = SistemaOrdenes(AdaptadorProveedorV1())
        r1 = sistema.crear_orden("C1", 100.0, ["A"])
        sistema.servicio_pago = AdaptadorProveedorV2()
        r2 = sistema.crear_orden("C2", 200.0, ["B"])

        id1 = r1['orden']['id']
        id2 = r2['orden']['id']
        self.assertEqual(id2, id1 + 1)


# ══════════════════════════════════════════════════════════════════════════════
# REQ-08 — Consistencia de rechazos entre proveedores
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ08_ConsistenciaRechazos(unittest.TestCase):
    """
    REQ-08: Desde la perspectiva del SistemaOrdenes, rechazos de V1 y V2
    deben producir exactamente el mismo resultado estructural.
    """

    def test_monto_negativo_rechazado_por_ambos_proveedores(self):
        for adaptador in [AdaptadorProveedorV1(), AdaptadorProveedorV2()]:
            with self.subTest(adaptador=type(adaptador).__name__):
                sistema = SistemaOrdenes(adaptador)
                r = sistema.crear_orden("C", -10.0, ["X"])
                # El sistema rechaza monto negativo antes de llegar al proveedor
                # o bien el proveedor lo rechaza — en ambos casos exito=False
                self.assertFalse(r['exito'])
                self.assertIsNone(r['orden'])

    def test_monto_excesivo_rechazado_por_ambos(self):
        for adaptador in [AdaptadorProveedorV1(), AdaptadorProveedorV2()]:
            with self.subTest(adaptador=type(adaptador).__name__):
                sistema = SistemaOrdenes(adaptador)
                r = sistema.crear_orden("C", 99999.0, ["X"])
                self.assertFalse(r['exito'])

    def test_rechazo_no_genera_orden_en_ninguno(self):
        """Un pago rechazado no debe registrar orden en el historial"""
        for adaptador in [AdaptadorProveedorV1(), AdaptadorProveedorV2()]:
            with self.subTest(adaptador=type(adaptador).__name__):
                sistema = SistemaOrdenes(adaptador)
                sistema.crear_orden("C", -1.0, ["X"])
                self.assertEqual(len(sistema.obtener_ordenes()), 0)

    def test_estructura_de_error_es_identica(self):
        """La estructura del dict de error debe ser la misma para V1 y V2"""
        s1 = SistemaOrdenes(AdaptadorProveedorV1())
        s2 = SistemaOrdenes(AdaptadorProveedorV2())
        r1 = s1.crear_orden("C", -10.0, ["X"])
        r2 = s2.crear_orden("C", -10.0, ["X"])

        self.assertEqual(set(r1.keys()), set(r2.keys()))
        self.assertEqual(r1['exito'], r2['exito'])
        self.assertIsNone(r1['orden'])
        self.assertIsNone(r2['orden'])


# ══════════════════════════════════════════════════════════════════════════════
# REQ-09 — El sistema acoplado es frágil (contraste)
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ09_SistemaAcopladoFragil(unittest.TestCase):
    """
    REQ-09: Demostrar que el sistema acoplado (sin adaptador) NO puede
    funcionar con el proveedor V2 sin modificar su código fuente.
    """

    def test_sistema_acoplado_depende_de_executeTransaction(self):
        """SistemaAcoplado usa directamente executeTransaction de V1"""
        sistema = SistemaOrdenesAcoplado()
        self.assertTrue(hasattr(sistema.proveedor, 'executeTransaction'),
                        "El sistema acoplado debe tener proveedor con executeTransaction")

    def test_sistema_acoplado_depende_de_resultCode(self):
        """SistemaAcoplado lee el campo 'resultCode' que no existe en V2"""
        sistema = SistemaOrdenesAcoplado()
        r = sistema.proveedor.executeTransaction("CLI", 100.0)
        self.assertIn('resultCode', r)

    def test_sistema_acoplado_falla_con_interfaz_v2(self):
        """
        Si intentamos sustituir el proveedor por V2 en el sistema acoplado,
        el código se rompería porque lee 'resultCode' que no existe en V2.
        Debe lanzar KeyError — eso evidencia la fragilidad del acoplamiento.
        """
        sistema = SistemaOrdenesAcoplado()
        # Inyectamos V2 donde el sistema espera V1 — incompatibilidad de interfaz
        sistema.proveedor = ProveedorExternoV2()

        # El sistema acoplado llama executeTransaction (no existe en V2)
        # o bien lee resultado['resultCode'] que V2 no devuelve → KeyError/AttributeError
        with self.assertRaises((KeyError, AttributeError, TypeError),
                               msg="El sistema acoplado debe romperse al usar V2"):
            sistema.crear_orden("CLI001", 100.0, ["Item"])

    def test_sistema_desacoplado_no_falla_con_ninguno(self):
        """
        Contraste: el sistema con adaptador funciona con ambos proveedores
        sin ningún cambio en SistemaOrdenes.
        """
        for adaptador in [AdaptadorProveedorV1(), AdaptadorProveedorV2()]:
            with self.subTest(adaptador=type(adaptador).__name__):
                sistema = SistemaOrdenes(adaptador)
                r = sistema.crear_orden("CLI", 100.0, ["Item"])
                self.assertTrue(r['exito'])


# ══════════════════════════════════════════════════════════════════════════════
# REQ-10 — Inyección de dependencias e intercambiabilidad
# ══════════════════════════════════════════════════════════════════════════════

class TestREQ10_InyeccionDependencias(unittest.TestCase):
    """
    REQ-10: SistemaOrdenes recibe su servicio de pago por inyección de
    dependencias, lo que permite reemplazarlo sin tocar el código del sistema.
    """

    def test_sistema_recibe_adaptador_en_constructor(self):
        """El adaptador se pasa en __init__, no se crea dentro del sistema"""
        adaptador = AdaptadorProveedorV1()
        sistema = SistemaOrdenes(adaptador)
        self.assertIs(sistema.servicio_pago, adaptador)

    def test_se_puede_reemplazar_adaptador_en_runtime(self):
        sistema = SistemaOrdenes(AdaptadorProveedorV1())
        adaptador_v2 = AdaptadorProveedorV2()
        sistema.servicio_pago = adaptador_v2
        self.assertIs(sistema.servicio_pago, adaptador_v2)

    def test_cualquier_servicio_pago_es_aceptado(self):
        """
        SistemaOrdenes acepta cualquier objeto que implemente ServicioPago,
        no solo V1 o V2.
        """
        class ProveedorTestero(ServicioPago):
            def procesarPago(self, clienteId, monto):
                return {'estado': 'aprobado', 'codigoAutorizacion': 'TEST-OK'}

        sistema = SistemaOrdenes(ProveedorTestero())
        r = sistema.crear_orden("C", 1.0, ["X"])
        self.assertTrue(r['exito'])
        self.assertEqual(r['orden']['codigo_autorizacion'], 'TEST-OK')

    def test_sistema_ordenes_no_crea_adaptador_internamente(self):
        """
        El código de SistemaOrdenes no debe instanciar ningún adaptador;
        siempre debe recibirlo por inyección.
        """
        import src.core.sistema_ordenes as mod
        source = mod.__file__
        with open(source, encoding='utf-8') as f:
            contenido = f.read()
        self.assertNotIn('AdaptadorProveedorV1', contenido)
        self.assertNotIn('AdaptadorProveedorV2', contenido)

    def test_firma_constructor_acepta_servicio_pago(self):
        """__init__ de SistemaOrdenes recibe exactamente servicio_pago"""
        import inspect
        sig = inspect.signature(SistemaOrdenes.__init__)
        self.assertIn('servicio_pago', sig.parameters)


if __name__ == '__main__':
    unittest.main(verbosity=2)
