"""
Script de demostración del sistema con patrón Adaptador.
Muestra los 6 pasos del taller de forma interactiva.
"""
from src.core.sistema_ordenes import SistemaOrdenes
from src.adapters.adaptador_proveedor_v1 import AdaptadorProveedorV1
from src.adapters.adaptador_proveedor_v2 import AdaptadorProveedorV2
from src.sistema_acoplado import SistemaOrdenesAcoplado


def imprimir_seccion(titulo: str):
    """Imprime un separador visual"""
    print("\n" + "=" * 70)
    print(f"  {titulo}")
    print("=" * 70 + "\n")


def paso_1_sistema_acoplado():
    """PASO 1: Demostrar el sistema acoplado"""
    imprimir_seccion("PASO 1: Sistema Acoplado (Implementación Ingenua)")
    
    sistema = SistemaOrdenesAcoplado()
    
    print("🔴 PROBLEMA: Sistema acoplado directamente al proveedor externo")
    print("   - Usa nombres específicos del proveedor (executeTransaction)")
    print("   - Depende de la estructura exacta de respuesta (resultCode, authId)")
    print("   - Cualquier cambio en el proveedor requiere modificar este código\n")
    
    print("📝 Creando orden con pago exitoso...")
    resultado = sistema.crear_orden("CLI001", 150.0, ["Laptop", "Mouse"])
    print(f"   ✓ Resultado: {resultado['mensaje']}")
    if resultado['exito']:
        print(f"   ✓ Código autorización: {resultado['orden']['codigo_autorizacion']}")
    
    print("\n📝 Creando orden con pago rechazado (monto inválido)...")
    resultado = sistema.crear_orden("CLI002", -10.0, ["Teclado"])
    print(f"   ✗ Resultado: {resultado['mensaje']}")
    
    print("\n⚠️  CONCLUSIÓN: El sistema funciona, pero está frágil ante cambios")


def paso_2_analisis_impacto():
    """PASO 2: Análisis del impacto del cambio"""
    imprimir_seccion("PASO 2: Análisis de Impacto del Cambio")
    
    print("🔍 Si el proveedor cambia su interfaz de:")
    print("   executeTransaction(user, amount) → { resultCode, authId }")
    print("\n   A:")
    print("   processPayment(customerId, totalAmount) → { success, transactionId }")
    
    print("\n❌ Cambios necesarios en el código acoplado:")
    print("   1. Cambiar nombre del método llamado")
    print("   2. Cambiar nombres de parámetros")
    print("   3. Cambiar interpretación de la respuesta")
    print("   4. Cambiar extracción de campos")
    
    print("\n📊 Tipos de acoplamiento identificados:")
    print("   • Acoplamiento de Datos: estructura específica")
    print("   • Acoplamiento de Control: lógica basada en valores específicos")
    print("   • Acoplamiento Estructural: acceso directo a campos")
    print("   • Acoplamiento de Identidad: conoce nombres exactos")


def paso_3_contrato_interno():
    """PASO 3: Definición del contrato interno"""
    imprimir_seccion("PASO 3: Contrato Interno Estable")
    
    print("✅ Definición de la interfaz ServicioPago:")
    print("""
    class ServicioPago(ABC):
        @abstractmethod
        def procesarPago(clienteId: str, monto: float) -> dict:
            # Retorna: { 'estado': str, 'codigoAutorizacion': str }
            pass
    """)
    
    print("📌 Características del contrato interno:")
    print("   • Nombres estandarizados (clienteId, monto)")
    print("   • Estructura de respuesta consistente")
    print("   • Independiente de proveedores externos")
    print("   • NO cambia aunque cambien los proveedores")


def paso_4_demostracion_adaptador():
    """PASO 4: Demostración del Adaptador"""
    imprimir_seccion("PASO 4: Sistema con Adaptador")
    
    print("🟢 SOLUCIÓN: Usar Adaptador para desacoplar\n")
    
    # Usar proveedor V1 con adaptador
    print("--- Usando Proveedor V1 ---")
    adaptador_v1 = AdaptadorProveedorV1()
    sistema = SistemaOrdenes(adaptador_v1)
    
    print("📝 Creando orden con Proveedor V1...")
    resultado = sistema.crear_orden("CLI003", 250.0, ["Monitor", "Webcam", "Auriculares"])
    print(f"   ✓ Resultado: {resultado['mensaje']}")
    if resultado['exito']:
        print(f"   ✓ Código autorización: {resultado['orden']['codigo_autorizacion']}")
        print(f"   ✓ Items: {', '.join(resultado['orden']['items'])}")
    
    # Cambiar a proveedor V2
    print("\n--- Cambiando a Proveedor V2 (interfaz diferente) ---")
    adaptador_v2 = AdaptadorProveedorV2()
    sistema.servicio_pago = adaptador_v2
    
    print("📝 Creando orden con Proveedor V2...")
    resultado = sistema.crear_orden("CLI004", 350.0, ["iPhone", "AirPods", "Cargador"])
    print(f"   ✓ Resultado: {resultado['mensaje']}")
    if resultado['exito']:
        print(f"   ✓ Código autorización: {resultado['orden']['codigo_autorizacion']}")
        print(f"   ✓ Items: {', '.join(resultado['orden']['items'])}")
    
    print(f"\n📊 Total de órdenes creadas: {len(sistema.obtener_ordenes())}")
    print("\n✨ VENTAJA: El sistema principal NO se modificó al cambiar de proveedor")


def paso_5_pruebas():
    """PASO 5: Validación mediante pruebas"""
    imprimir_seccion("PASO 5: Validación con Pruebas Automatizadas")
    
    print("🧪 Ejecutando pruebas automatizadas...\n")
    print("   Para ver las pruebas completas, ejecuta:")
    print("   $ python -m pytest src/tests/ -v\n")
    
    print("   Pruebas disponibles:")
    print("   ✓ test_sistema_acoplado.py - Demuestra fragilidad")
    print("   ✓ test_adaptadores.py - Valida robustez con adaptador")
    
    print("\n🎯 Verificación rápida:")
    
    # Prueba con V1
    adaptador_v1 = AdaptadorProveedorV1()
    sistema_v1 = SistemaOrdenes(adaptador_v1)
    r1 = sistema_v1.crear_orden("TEST1", 100.0, ["Item 1"])
    print(f"   ✓ Proveedor V1: {'PASS' if r1['exito'] else 'FAIL'}")
    
    # Prueba con V2
    adaptador_v2 = AdaptadorProveedorV2()
    sistema_v2 = SistemaOrdenes(adaptador_v2)
    r2 = sistema_v2.crear_orden("TEST2", 200.0, ["Item 2"])
    print(f"   ✓ Proveedor V2: {'PASS' if r2['exito'] else 'FAIL'}")
    
    # Prueba de cambio
    sistema = SistemaOrdenes(adaptador_v1)
    sistema.servicio_pago = adaptador_v2
    r3 = sistema.crear_orden("TEST3", 300.0, ["Item 3"])
    print(f"   ✓ Cambio de proveedor: {'PASS' if r3['exito'] else 'FAIL'}")


def paso_6_segundo_proveedor():
    """PASO 6: Simulación de segundo proveedor"""
    imprimir_seccion("PASO 6: Segundo Proveedor (Opcional)")
    
    print("🌟 Demostración: Sistema funciona con múltiples proveedores\n")
    
    adaptador_v1 = AdaptadorProveedorV1()
    adaptador_v2 = AdaptadorProveedorV2()
    sistema = SistemaOrdenes(adaptador_v1)
    
    print("📝 Escenario: Migración gradual de proveedores")
    print("   Algunas transacciones usan V1, otras usan V2\n")
    
    # Orden con V1
    sistema.servicio_pago = adaptador_v1
    r1 = sistema.crear_orden("A001", 100.0, ["Producto 1"])
    print(f"   Orden 1 (V1): {r1['orden']['codigo_autorizacion'] if r1['exito'] else 'Error'}")
    
    # Orden con V2
    sistema.servicio_pago = adaptador_v2
    r2 = sistema.crear_orden("A002", 200.0, ["Producto 2"])
    print(f"   Orden 2 (V2): {r2['orden']['codigo_autorizacion'] if r2['exito'] else 'Error'}")
    
    # Orden con V1
    sistema.servicio_pago = adaptador_v1
    r3 = sistema.crear_orden("A003", 300.0, ["Producto 3"])
    print(f"   Orden 3 (V1): {r3['orden']['codigo_autorizacion'] if r3['exito'] else 'Error'}")
    
    print(f"\n✅ Total de órdenes procesadas: {len(sistema.obtener_ordenes())}")
    print("   ✨ El sistema principal NO sufrió cambios")


def resumen_final():
    """Resumen de conclusiones"""
    imprimir_seccion("RESUMEN Y CONCLUSIONES")
    
    print("📚 Respuestas a las preguntas del taller:\n")
    
    print("1️⃣ ¿Qué tipo de acoplamiento existía inicialmente?")
    print("   • Acoplamiento estructural (estructura de datos)")
    print("   • Acoplamiento de control (lógica basada en valores específicos)")
    print("   • Acoplamiento de identidad (nombres de métodos y clases)")
    print()
    
    print("2️⃣ ¿Qué cambios ahora quedan encapsulados?")
    print("   • Cambios en nombres de métodos del proveedor")
    print("   • Cambios en nombres de parámetros")
    print("   • Cambios en estructura de respuesta")
    print("   • Cambios en valores y códigos de estado")
    print()
    
    print("3️⃣ ¿El adaptador mejora la modificabilidad?")
    print("   ✅ SÍ: Los cambios en proveedores no afectan al sistema principal")
    print("   ✅ Se pueden agregar nuevos proveedores sin modificar código existente")
    print("   ✅ Se puede cambiar de proveedor en tiempo de ejecución")
    print()
    
    print("4️⃣ ¿Qué costo introduce esta solución?")
    print("   • Capa adicional de abstracción")
    print("   • Pequeño overhead de traducción")
    print("   • Necesidad de mantener adaptadores actualizados")
    print("   • Código adicional (pero localizado y cohesivo)")
    print()
    
    print("5️⃣ ¿En qué escenario el adaptador no sería suficiente?")
    print("   • Cambios semánticos profundos (no solo estructurales)")
    print("   • Cambios en el modelo de negocio del proveedor")
    print("   • Incompatibilidades de protocolo (REST vs GraphQL vs SOAP)")
    print("   • Requisitos de transacciones distribuidas complejas")
    print()
    
    print("🎓 CONCLUSIÓN GENERAL:")
    print("   El patrón Adaptador es efectivo para encapsular cambios")
    print("   estructurales y garantizar la estabilidad del sistema principal.")


def main():
    """Función principal que ejecuta la demostración completa"""
    print("\n" + "🎯" * 35)
    print("   TALLER: INTEROPERABILIDAD CON PATRÓN ADAPTADOR")
    print("   Ingeniería de Software II")
    print("🎯" * 35)
    
    paso_1_sistema_acoplado()
    paso_2_analisis_impacto()
    paso_3_contrato_interno()
    paso_4_demostracion_adaptador()
    paso_5_pruebas()
    paso_6_segundo_proveedor()
    resumen_final()
    
    print("\n" + "=" * 70)
    print("  ✅ Demostración completada")
    print("  📁 Revisa los archivos en src/ para más detalles")
    print("  🧪 Ejecuta: python -m pytest src/tests/ -v")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
