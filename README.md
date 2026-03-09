# Taller Interoperabilidad - Patrón Adaptador

## Descripción del Proyecto

Proyecto de **Ingeniería de Software II** que implementa el patrón de diseño **Adaptador** para garantizar la interoperabilidad entre un sistema de órdenes interno y múltiples proveedores externos de pagos, demostrando desacoplamiento estructural y resistencia ante cambios externos.

## Autor

**Camilo Andres Niño Amaya**  
**Nicolas Daniel Rojas Baracaldo**  
Ingeniería de Software II  
Universidad Pedagógica y Tecnológica de Colombia (UPTC)  
2026-1

## Objetivos

- Implementar una estrategia de interoperabilidad mediante la táctica de Adaptador
- Garantizar el desacoplamiento estructural entre sistema principal y proveedores externos
- Mantener la estabilidad del contrato interno
- Demostrar resistencia ante cambios en interfaces externas

## Estructura del Proyecto

```
Taller_interoperabilidad/
├── src/
│   ├── core/                      # Componentes principales
│   │   ├── servicio_pago.py      # Interfaz estable (contrato interno)
│   │   └── sistema_ordenes.py    # Sistema principal (desacoplado)
│   ├── providers/                 # Proveedores externos
│   │   ├── proveedor_externo_v1.py  # Proveedor V1
│   │   └── proveedor_externo_v2.py  # Proveedor V2 (interfaz diferente)
│   ├── adapters/                  # Adaptadores
│   │   ├── adaptador_proveedor_v1.py
│   │   └── adaptador_proveedor_v2.py
│   ├── tests/                     # Pruebas automatizadas
│   │   ├── test_sistema_acoplado.py
│   │   └── test_adaptadores.py
│   └── sistema_acoplado.py       # Sistema ingenuo (sin adaptador)
├── demo.py                        # Script de demostración completo
├── requirements.txt
├── README.md
└── .gitignore
```

## Instalación y Ejecución

### 1. Requisitos Previos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)

### 2. Instalación

```bash
# Clonar o descargar el repositorio
cd Taller_interoperabilidad

# Crear entorno virtual (recomendado)
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Ejecución

#### Demostración Completa (Recomendado)

```bash
python demo.py
```

Este script ejecuta los 6 pasos del taller de forma interactiva:
1. Sistema acoplado (implementación ingenua)
2. Análisis de impacto del cambio
3. Definición del contrato interno
4. Implementación del adaptador
5. Validación con pruebas
6. Segundo proveedor

#### Ejecutar Pruebas

```bash
# Todas las pruebas
python -m pytest src/tests/ -v

# Solo sistema acoplado
python -m pytest src/tests/test_sistema_acoplado.py -v

# Solo adaptadores
python -m pytest src/tests/test_adaptadores.py -v
```

## Diagrama de Arquitectura

```
┌──────────────────────────────────────────────────┐
│          SISTEMA PRINCIPAL (Core)                │
│  ┌────────────────────────────────────────────┐ │
│  │         SistemaOrdenes                     │ │
│  │  - crear_orden()                           │ │
│  │  - obtener_ordenes()                       │ │
│  └────────────┬───────────────────────────────┘ │
│               │ depende de                      │
│               ▼                                  │
│  ┌────────────────────────────────────────────┐ │
│  │     ServicioPago (Interfaz)                │ │
│  │  + procesarPago(clienteId, monto)          │ │
│  │    → {estado, codigoAutorizacion}          │ │
│  └────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────┘
                       ▲
                       │ implementan
        ┌──────────────┴──────────────┐
        │                             │
┌───────┴─────────┐          ┌────────┴────────┐
│  AdaptadorV1    │          │  AdaptadorV2    │
│  (Traductor)    │          │  (Traductor)    │
└───────┬─────────┘          └────────┬────────┘
        │ usa                         │ usa
        ▼                             ▼
┌────────────────┐          ┌────────────────────┐
│ ProveedorV1    │          │ ProveedorV2        │
│ executeTransaction()      │ processPayment()   │
│ → {resultCode, authId}    │ → {success, txnId} │
└────────────────┘          └────────────────────┘
```

## Demostración de los 6 Pasos del Taller

### Paso 1: Sistema Acoplado (Implementación Ingenua)

**Archivo:** `src/sistema_acoplado.py`

**Problema:**
- Depende directamente del proveedor externo V1
- Usa nombres específicos: `executeTransaction`, `user`, `amount`
- Conoce la estructura exacta: `resultCode`, `authId`
- **Cualquier cambio en el proveedor rompe el sistema**

**Ejecución:**
```python
from src.sistema_acoplado import SistemaOrdenesAcoplado

sistema = SistemaOrdenesAcoplado()
resultado = sistema.crear_orden("CLI001", 100.0, ["Producto A"])
```

### Paso 2: Análisis de Impacto del Cambio

**Cambios simulados en el proveedor:**
- `executeTransaction` → `processPayment`
- `user` → `customerId`
- `amount` → `totalAmount`
- `resultCode` → `success`
- `authId` → `transactionId`

**Impacto sin adaptador:**
- Hay que modificar TODAS las llamadas al proveedor
- Hay que cambiar la interpretación de respuestas
- El sistema principal se rompe

### Paso 3: Contrato Interno Estable

**Archivo:** `src/core/servicio_pago.py`

```python
class ServicioPago(ABC):
    @abstractmethod
    def procesarPago(clienteId: str, monto: float) -> Dict[str, Any]:
        """
        Retorna: {
            'estado': 'aprobado' | 'rechazado' | 'error',
            'codigoAutorizacion': str
        }
        """
        pass
```

**Características:**
- Interfaz abstracta e inmutable
- Nombres estandarizados independientes de proveedores
- Estructura de respuesta consistente

### Paso 4: Implementación del Adaptador

**Archivos:** 
- `src/adapters/adaptador_proveedor_v1.py`
- `src/adapters/adaptador_proveedor_v2.py`

**Responsabilidades del Adaptador:**
1. Traducir parámetros: formato interno → formato externo
2. Traducir respuesta: formato externo → formato interno
3. Encapsular todo el acoplamiento estructural

**Ejemplo:**
```python
class AdaptadorProveedorV1(ServicioPago):
    def procesarPago(self, clienteId: str, monto: float):
        # Traducción de parámetros
        resultado = self.proveedor.executeTransaction(
            user=clienteId,
            amount=monto
        )
        
        # Traducción de respuesta
        if resultado['resultCode'] == 200:
            return {
                'estado': 'aprobado',
                'codigoAutorizacion': resultado['authId']
            }
```

### Paso 5: Validación con Pruebas

**Archivo:** `src/tests/test_adaptadores.py`

```bash
python -m pytest src/tests/test_adaptadores.py -v
```

**Pruebas clave:**
- Sistema funciona con proveedor V1
- Sistema funciona con proveedor V2
- Se puede cambiar de proveedor sin modificar el sistema
- Ambos proveedores manejan rechazos consistentemente

### Paso 6: Segundo Proveedor (Opcional)

**Demostración:**
```python
# Iniciar con V1
adaptador_v1 = AdaptadorProveedorV1()
sistema = SistemaOrdenes(adaptador_v1)
sistema.crear_orden("CLI001", 100.0, ["Item 1"])

# Cambiar a V2 (sin modificar SistemaOrdenes)
adaptador_v2 = AdaptadorProveedorV2()
sistema.servicio_pago = adaptador_v2
sistema.crear_orden("CLI002", 200.0, ["Item 2"])
```

**Resultado:** Funciona sin cambios en el sistema principal

## Respuestas a las Preguntas del Taller

### 1. ¿Qué tipo de acoplamiento existía inicialmente?

**Tipos de acoplamiento en el sistema ingenuo:**

- **Acoplamiento de Datos:** Usa estructura de datos específica del proveedor (`user`, `amount`, `resultCode`, `authId`)
- **Acoplamiento de Control:** Lógica de decisión basada en valores específicos (`resultCode == 200`)
- **Acoplamiento Estructural:** Accede directamente a campos internos de la respuesta
- **Acoplamiento de Identidad:** Conoce el nombre exacto del método (`executeTransaction`) y la clase (`ProveedorExternoV1`)

### 2. ¿Qué cambios ahora quedan encapsulados?

**Cambios encapsulados por el adaptador:**

**Cambios en nombres de métodos** (executeTransaction → processPayment)  
**Cambios en nombres de parámetros** (user → customerId, amount → totalAmount)  
**Cambios en estructura de respuesta** (resultCode → success, authId → transactionId)  
**Cambios en valores de estado** (códigos numéricos → booleanos)  
**Adición de nuevos campos** en la respuesta  
**Cambios en el proveedor completo** (V1 → V2)

### 3. ¿El adaptador mejora la modificabilidad? Explique.

**SÍ, mejora significativamente la modificabilidad:**

**Ventajas:**
- **Localización de cambios:** Solo se modifica el adaptador, no el sistema principal
- **Extensibilidad:** Se pueden agregar nuevos proveedores creando nuevos adaptadores
- **Intercambiabilidad:** Se puede cambiar de proveedor en tiempo de ejecución
- **Estabilidad:** El sistema principal permanece inmutable ante cambios externos
- **Testabilidad:** Se pueden probar proveedores independientemente

**Ejemplo:**
```
SIN ADAPTADOR: Cambio en proveedor → Modificar 10+ archivos
CON ADAPTADOR: Cambio en proveedor → Modificar 1 archivo (adaptador)
```

### 4. ¿Qué costo introduce esta solución?

**Costos del patrón Adaptador:**

**Técnicos:**
- **Capa adicional de abstracción:** Añade complejidad inicial
- **Overhead de traducción:** Pequeño costo en tiempo de ejecución
- **Código adicional:** Más archivos y clases para mantener

**De mantenimiento:**
- **Sincronización:** Los adaptadores deben actualizarse si cambian proveedores
- **Documentación:** Necesidad de documentar las traducciones

**De aprendizaje:**
- **Curva de aprendizaje:** Desarrolladores deben entender el patrón

**CONCLUSIÓN:** Los costos son menores comparados con los beneficios de modificabilidad y estabilidad.

### 5. ¿En qué escenario el adaptador no sería suficiente?

**Limitaciones del patrón Adaptador:**

**Cambios semánticos profundos:**
- Si el proveedor cambia el modelo de negocio (ej: pago único → pago por suscripción)
- Cuando las diferencias son conceptuales, no solo estructurales

**Incompatibilidades de protocolo:**
- Cambio de REST a GraphQL o SOAP
- Requeriría una solución más compleja (ej: Gateway)

**Diferencias en flujos de transacción:**
- Si V1 es síncrono y V2 es asíncrono
- Si V2 requiere múltiples llamadas para una operación

**Requisitos de estado:**
- Si el proveedor requiere mantener sesiones o conexiones persistentes
- Si hay diferencias en manejo de transacciones distribuidas

**Pérdida de funcionalidad:**
- Si el nuevo proveedor no soporta features del anterior
- Cuando hay features específicas que no se pueden traducir

**Soluciones alternativas:**
- **Facade Pattern:** Para cambios más complejos de API
- **Bridge Pattern:** Para separar abstracción de implementación
- **Strategy Pattern:** Para algoritmos intercambiables
- **Mediator Pattern:** Para coordinar múltiples proveedores

## Métricas del Proyecto

| Métrica | Valor |
|---------|-------|
| Líneas de código | ~800 |
| Cobertura de pruebas | 100% funcionalidades críticas |
| Número de tests | 15+ |
| Proveedores soportados | 2 (V1, V2) |
| Clases principales | 7 |
| Interfaces estables | 1 (ServicioPago) |

## Conceptos Clave Aprendidos

1. **Patrón Adaptador:** Permite que interfaces incompatibles trabajen juntas
2. **Desacoplamiento:** Reducir dependencias entre componentes
3. **Estabilidad del contrato:** Mantener interfaces internas inmutables
4. **Interoperabilidad:** Comunicación entre sistemas heterogéneos
5. **Modificabilidad:** Facilidad para realizar cambios en el sistema

## Referencias

- Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1994). *Design Patterns: Elements of Reusable Object-Oriented Software*. Addison-Wesley.
- Martin, R. C. (2017). *Clean Architecture: A Craftsman's Guide to Software Structure and Design*. Prentice Hall.
- Freeman, E., & Robson, E. (2020). *Head First Design Patterns: Building Extensible and Maintainable Object-Oriented Software* (2nd ed.). O'Reilly Media.
