# Entregables — Taller Interoperabilidad
**Ingeniería de Software II · Patrón Adaptador (GoF)**

---

## 1. Descripción del Problema

Un sistema de órdenes internas necesita procesar pagos a través de proveedores externos.
El problema: cada proveedor tiene una interfaz completamente diferente (nombres de métodos,
parámetros y esquemas de respuesta incompatibles). Sin un mecanismo de adaptación, el sistema
principal quedaría acoplado a un solo proveedor y cada cambio requeriría modificar el código
de negocio.

**Solución aplicada:** Patrón Adaptador (GoF) mediante inyección de dependencias.

---

## 2. Estructura del Proyecto

```
src/
├── core/
│   ├── servicio_pago.py          # Interfaz abstracta (contrato interno)
│   └── sistema_ordenes.py        # Lógica de negocio — solo conoce ServicioPago
├── providers/
│   ├── proveedor_externo_v1.py   # Proveedor externo V1 (interfaz incompatible)
│   └── proveedor_externo_v2.py   # Proveedor externo V2 (interfaz diferente)
├── adapters/
│   ├── adaptador_proveedor_v1.py # Traduce V1 → contrato interno
│   └── adaptador_proveedor_v2.py # Traduce V2 → contrato interno
├── sistema_acoplado.py           # Contraste: sistema SIN adaptador (frágil)
└── tests/
    ├── test_interoperabilidad.py # Suite completa de requisitos (50 tests)
    ├── test_adaptadores.py       # Tests unitarios de adaptadores
    └── test_sistema_acoplado.py  # Demostración de fragilidad del acoplamiento

app/                              # Capa de presentación (Flask N-Capas)
├── routes/                       # Controladores HTTP
├── services/                     # Servicios de aplicación
├── templates/                    # UI web
└── static/                       # CSS + JS
```

---

## 3. Interfaces Externas (Incompatibles Entre Sí)

| Aspecto | Proveedor V1 | Proveedor V2 |
|---|---|---|
| Método | `executeTransaction()` | `processPayment()` |
| Param. cliente | `user` | `customerId` |
| Param. monto | `amount` | `totalAmount` |
| Param. moneda | `currency` | `currencyCode` |
| Campo estado | `resultCode` (int: 200/400/500) | `success` (bool) |
| Campo autorización | `authId` | `transactionId` |
| Campo extra | `timestamp` | `processedAt`, `errorMessage` |

**Conclusión:** intercambiar V1 por V2 sin un adaptador rompe el sistema
(levanta `KeyError` al leer `resultCode` que V2 no devuelve).

---

## 4. Contrato Interno (`ServicioPago`)

```python
class ServicioPago(ABC):
    @abstractmethod
    def procesarPago(self, clienteId: str, monto: float) -> Dict[str, Any]:
        # Retorna SIEMPRE:
        # { 'estado': 'aprobado' | 'rechazado' | 'error',
        #   'codigoAutorizacion': str }
```

Este contrato **no cambia** aunque cambien los proveedores externos.
`SistemaOrdenes` solo depende de él — nunca de `ProveedorExternoV1` ni `ProveedorExternoV2`.

---

## 5. Traducción Realizada por Cada Adaptador

### AdaptadorProveedorV1
```
Parámetros (interno → externo):
  clienteId → user
  monto     → amount
  (agrega)    currency = "USD"

Respuesta (externo → interno):
  resultCode 200 → estado: 'aprobado'
  resultCode 400 → estado: 'rechazado'
  resultCode 500 → estado: 'error'
  authId         → codigoAutorizacion
  (ignora)         timestamp
```

### AdaptadorProveedorV2
```
Parámetros (interno → externo):
  clienteId → customerId
  monto     → totalAmount
  (agrega)    currencyCode = "USD"

Respuesta (externo → interno):
  success: true  → estado: 'aprobado'
  success: false → estado: 'rechazado'
  transactionId  → codigoAutorizacion
  (ignora)         processedAt, errorMessage
```

---

## 6. Requisitos de Interoperabilidad Verificados

| # | Requisito | Tests | Resultado |
|---|---|---|---|
| REQ-01 | `ServicioPago` es interfaz abstracta e inmutable | 5 | ✅ PASSED |
| REQ-02 | Adaptadores implementan el contrato normalizado | 7 | ✅ PASSED |
| REQ-03 | V1 y V2 tienen interfaces externas incompatibles | 7 | ✅ PASSED |
| REQ-04 | `SistemaOrdenes` no conoce proveedores específicos | 3 | ✅ PASSED |
| REQ-05 | Traducción correcta de parámetros en ambos adaptadores | 4 | ✅ PASSED |
| REQ-06 | Traducción correcta de respuestas al formato interno | 8 | ✅ PASSED |
| REQ-07 | Cambio de proveedor en runtime sin perder historial | 3 | ✅ PASSED |
| REQ-08 | Ambos proveedores manejan rechazos de forma consistente | 4 | ✅ PASSED |
| REQ-09 | El sistema acoplado es frágil (contraste demostrado) | 4 | ✅ PASSED |
| REQ-10 | Inyección de dependencias permite cualquier proveedor | 5 | ✅ PASSED |
| **Total** | | **50 tests** | **50/50 PASSED** |

### Ejecutar pruebas

```bash
python -m pytest src/tests/test_interoperabilidad.py -v
```

Salida esperada:
```
50 passed, 8 subtests passed in 0.04s
```

---

## 7. Demostración de Fragilidad (REQ-09)

El test `test_sistema_acoplado_falla_con_interfaz_v2` demuestra que el sistema
**sin adaptador** lanza una excepción al recibir el proveedor V2:

```python
sistema = SistemaOrdenesAcoplado()
sistema.proveedor = ProveedorExternoV2()       # ← sustituimos V1 por V2
sistema.crear_orden("CLI001", 100.0, ["Item"]) # ← KeyError: 'resultCode'
                                               #   V2 no tiene ese campo
```

En cambio, con el patrón Adaptador:

```python
# SistemaOrdenes con V1
sistema = SistemaOrdenes(AdaptadorProveedorV1())
sistema.crear_orden("CLI", 100.0, ["X"])  # ✅ funciona

# Mismo SistemaOrdenes con V2 — cero cambios en el sistema
sistema.servicio_pago = AdaptadorProveedorV2()
sistema.crear_orden("CLI", 200.0, ["Y"])  # ✅ funciona igual
```

---

## 8. Cambio de Proveedor en Runtime (REQ-07)

```python
sistema = SistemaOrdenes(AdaptadorProveedorV1())

orden1 = sistema.crear_orden("C1", 100.0, ["A"])
# orden1['orden']['codigo_autorizacion'] → "AUTH-C1-..."

sistema.servicio_pago = AdaptadorProveedorV2()   # cambio en runtime

orden2 = sistema.crear_orden("C2", 200.0, ["B"])
# orden2['orden']['codigo_autorizacion'] → "TXN-C2-..."

len(sistema.obtener_ordenes())  # → 2  (historial intacto)
```

---

## 9. Arquitectura N-Capas (Flask)

```
Presentación   app/templates/ + app/static/
               └── HTML/CSS/JS con dashboard de pagos en tiempo real

Controladores  app/routes/
               ├── POST /api/ordenes       → crear orden
               ├── GET  /api/ordenes       → listar historial
               ├── GET  /api/proveedores   → listar proveedores
               └── POST /api/proveedores/cambiar → cambiar adaptador en runtime

Servicios      app/services/
               ├── orden_service.py        → orquesta SistemaOrdenes
               └── proveedor_service.py    → gestiona el adaptador activo (singleton)

Dominio        src/
               ├── core/                  → lógica de negocio + contrato
               ├── adapters/              → adaptadores concretos
               └── providers/             → proveedores externos simulados
```

---

## 10. Autores

- Nicolas Rojas  
- Camilo Niño  

**Ingeniería de Software II — 2026**
