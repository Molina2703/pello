# Pello: informe de Fase 2 y contexto de arquitectura

**Fecha del informe:** 24 de octubre de 2026  
**Proyecto:** Pello / ATHIS DEV AUTOPILOT V1  
**Estado:** Fase 2 verificada con Codex SDK real para un ciclo pequeño. Pello V1 completo sigue pendiente.

## Para qué sirve este documento

Este informe reúne el estado implementado y la evidencia disponible para conversar decisiones de arquitectura. Distingue el alcance realmente construido de la visión futura del producto. La Fase 2 valida un flujo de principio a fin en un caso controlado; no valida todavía una plataforma autónoma completa, despliegue, integraciones externas, concurrencia ni operación sobre código no confiable.

## Resultado comprobado de Fase 2

Se ejecutó el proyecto `phase2-leads-retained`, tarea `T1`, con tres turnos reales del SDK oficial: el supervisor produjo el plan, un hilo separado ejecutó el trabajo y el supervisor revisó el resultado. El modelo disponible elegido fue `gpt-6-luna`, esfuerzo `low`, autenticado mediante la sesión ChatGPT ya configurada.

El ejecutor creó `leads.py`, una función determinista para normalizar registros ficticios de leads. Un verificador Python independiente ejecutó una suite externa de 12 pruebas: 12 aprobadas, 0 fallidas y 0 omitidas. El supervisor emitió `COMPLETE` al recibir esos resultados. Python también verificó correlación de proyecto/tarea, cambios de archivos, hashes de la suite, estado y límites; la decisión del modelo por sí sola no es autoridad para aprobar.

La suite automatizada local terminó con **43 pruebas aprobadas: 34 unitarias y 9 de integración local**. Estas integraciones prueban SQLite, procesos y gates con respuestas de modelo inyectadas; no son turnos de razonamiento real. El ciclo real anterior aporta la validación SDK. El proyecto terminado se abrió desde otro proceso sin producir turnos ni trabajo adicional. SQLite pasó su comprobación de integridad y los trabajos/eventos anteriores se conservaron.

La evidencia clasifica el ciclo como `REAL SDK VERIFIED`. No representa una factura en dólares. Los contadores acumulados finales del SDK suman 77.060 tokens de entrada y 1.555 de salida, incluidos 49.152 tokens de entrada en caché. La revisión usa el mismo hilo del supervisor e incluye la planificación en su total acumulado; no se debe contar dos veces.

## Necesidades que la solución cubre hoy

Pello ya puede recibir una especificación Markdown pequeña y convertirla en un plan tipado que queda guardado. Python transmite una tarea al hilo de ejecución separado sin copiar mensajes manualmente. La respuesta del ejecutor se registra como afirmaciones y observaciones diferenciadas. Una suite escrita y mantenida fuera de su workspace decide de manera independiente si la implementación pasó. El supervisor recibe esa verificación y produce una decisión final persistida.

El ciclo atiende necesidades concretas de trazabilidad y control: historial de intercambios, estado de tareas, roles y sesiones, IDs de turnos, reservas de operaciones, reportes y evidencia; formatos estructurados con validación estricta; un límite de tres turnos por ciclo; y estados de bloqueo cuando el resultado de una operación queda incierto. La CLI permite iniciar, consultar y reanudar un proyecto terminado o incompleto sin repetir operaciones completadas.

La instalación local también es reproducible para el entorno probado: Python aislado en `.venv`, dependencias fijadas, setup para Windows, puntos de entrada verificados y autenticación SDK existente comprobada sin mostrar credenciales. Fase 1 además ejecutó un turno real de prueba que produjo un módulo aritmético revisado y pasó seis pruebas independientes. Esto valida la integración básica del SDK, no el ciclo supervisor/ejecutor de Fase 2.

## Arquitectura actual

```mermaid
flowchart TD
    U[Usuario: spec Markdown y suite independiente] --> CLI[CLI Pello]
    CLI --> ORQ[SupervisedCycle en Python]
    ORQ <--> DB[(SQLite existente: jobs.sqlite3<br/>tablas legacy + pello_*)]
    ORQ -->|prompt / JSON tipado| SDK[Worker persistente del SDK<br/>durante el ciclo]
    SDK --> S[Hilo Codex: supervisor<br/>solo lectura solicitada]
    SDK --> E[Hilo Codex: ejecutor<br/>escritura en workspace solicitada]
    E --> W[Workspace Git local del proyecto]
    ORQ --> V[Verificador unittest<br/>proceso Python -I]
    V -->|resultado observado| ORQ
    ORQ --> R[Reporte + evidencia + hashes]
    ORQ -->|resultado real| S
```

La CLI es la interfaz local; no hay servicio residente, cola externa ni broker. `SupervisedCycle` coordina la máquina de estados y extiende el supervisor existente. `Bridge` añade tablas a la misma base SQLite para proyectos, tareas, sesiones, intercambios, migración y operaciones. Las tablas antiguas de trabajos/eventos no se sustituyen.

`messages.py` valida mensajes Pydantic estrictos, rechaza campos extra y verifica IDs y dependencias. `ai_supervisor.py` arma contexto JSON acotado e instrucciones distintas por rol. `SDKBackend` llama al adaptador de `engines.py`; un proceso worker conserva los handles de ambos hilos durante el ciclo. El ID de cada hilo se escribe en SQLite antes de iniciar su primer turno. El supervisor conserva el mismo hilo entre planificación y revisión.

El ejecutor escribe únicamente en el workspace del proyecto, con permisos solicitados `workspace_write`; el supervisor solicita `read_only`. Se configuran ambos sin MCP heredado, apps/plugins, búsqueda web ni agentes adicionales. Las pruebas de aceptación se copian fuera del workspace y se controlan por hash. El verificador corre con Python aislado (`-I`), entorno reducido y timeout; compara los hashes del código antes y después. Los cambios observados por Python se guardan aparte de la lista que declara el agente.

### Persistencia y recorrido de datos

1. Pello valida especificación y suite, fija el número esperado de pruebas y crea un workspace Git.
2. Reserva la operación `plan`, llama al supervisor y guarda su decisión y tareas estructuradas.
3. Reserva `execute`, inicia el hilo distinto del ejecutor y persiste su ID antes de inferencia. El resultado produce una captura de hashes.
4. Ejecuta la suite externa y registra conteos y log del verificador. El éxito exige el número esperado exacto, sin fallos ni omisiones, código sin cambios durante la verificación y suite íntegra.
5. Reserva `review`, presenta resultados al supervisor en el hilo retenido y persiste la decisión. Python impide aceptar `COMPLETE` si queda alguna tarea sin verificar.
6. Emite informe JSON/Markdown y cierra el worker al terminar el ciclo.

La base emplea, entre otras, las tablas `pello_projects`, `pello_tasks`, `pello_sessions`, `pello_exchanges`, `pello_operations` y `pello_migrations`. Hay claves únicas para rol por proyecto, ID de hilo, intercambio por tipo y operación por fase. Una operación marcada `IN_FLIGHT` sin resultado recuperable se bloquea para reconciliación; el sistema no afirma semántica de ejecución exactamente una vez ni cancela necesariamente el turno remoto tras un timeout.

## Qué cambió frente a Fase 1

En este historial, **Fase 1 fue la instalación y verificación inicial del prototipo**, no una versión autónoma completa. Instaló Python 3.12.6, Git, `.venv`, SDK oficial `openai-codex` 0.163.0 y comandos reproducibles. Reparó el cierre de conexiones SQLite en Windows, mejoró la terminación de procesos y comprobó la autenticación. Conservó el motor legado: supervisor determinista, trabajos y eventos, un adaptador Codex, demo clínica con mock, carpeta Git de trabajo y suite de ocho pruebas.

Fase 1 verificó dos cosas distintas: el demo mock rojo/verde (ocho pruebas finales) y un smoke test real del SDK de un turno, que escribió `pello_probe.py` y pasó seis pruebas. Ninguna de esas pruebas era un intercambio de planificación de IA con un ejecutor separado. El prototipo original daba por demostrada una corrección mock preprogramada y todavía tenía campos de reporte cuya semántica no probaba el éxito real del SDK; esos resultados no se usaron para validar Fase 2.

Fase 2 conserva la instalación y el flujo legado y los extiende. Añade planificación de IA, un rol supervisor y otro ejecutor con hilos distintos, mensajes estructurados, traspaso automático por Python, sesiones e intercambios persistidos, migración aditiva SQLite, verificación independiente y revisión posterior de IA. Añade `pello.cmd supervised` con opciones de estado/reanudación. También reemplaza el criterio de “se intentó una llamada” por resultados de turno completado con ID; arregla la persistencia de sesión antes de inferencia y retiene el worker SDK en el mismo proceso para que los handles de hilo vacío no tengan que reabrirse.

| Tema | Fase 1 | Fase 2 |
| --- | --- | --- |
| Planificación | Flujo determinista heredado | Supervisor IA produce plan tipado y tareas persistidas |
| Desarrollo | Demo de reparación mock y smoke SDK de un turno | Hilo ejecutor separado desarrolla una tarea del plan |
| Transferencia | No se validó puente supervisor/ejecutor | Mensajes correlacionados viajan automáticamente por Python |
| Validación | Demo clínica mock: 8 pruebas; smoke SDK: 6 pruebas | Suite externa real: 12/12; gate Python antes de revisión |
| Revisión | No hay revisión IA tras el verificador | Supervisor reusa su hilo y decide con evidencia del verificador |
| Persistencia | Jobs/eventos SQLite y evidencia básica | Añade proyectos, tareas, dos roles, intercambios y operaciones |
| Alcance real probado | Instalación + una llamada SDK independiente | Ciclo completo real de tres turnos, un solo task |
| Límites | Corrección mock prefijada, sin arquitectura de dos roles verificada | Sin rotación, reparaciones IA ni varias tareas ejecutadas |

## Archivos principales

- `athis_autopilot/supervised.py`: flujo, fases, verificador y gates.
- `athis_autopilot/bridge.py`: persistencia y reservas SQLite.
- `athis_autopilot/messages.py`: contratos estructurados.
- `athis_autopilot/ai_supervisor.py`: prompts/contexto por rol y backend.
- `athis_autopilot/engines.py`, `codex_worker.py`: worker SDK y procesos.
- `athis_autopilot/verification_worker.py`: runner independiente de pruebas.
- `athis_autopilot/cli.py`: comandos legados y `supervised`.
- `examples/leads/`: especificación y suite usada en el ciclo real.
- `reports/PHASE2.md`, `reports/phase2-result.json`: estado y resumen medido.
- `evidence/phase2/verified-live-cycle/`: intercambios SDK, IDs, reportes, suite y hashes.

El ZIP compañero contiene copias de esos módulos y evidencia seleccionada para que el informe se pueda leer sin abrir el repositorio. No incluye `.venv`, base de datos operacional, credenciales ni configuración privada.

## Límites y decisiones abiertas para conversar

La Fase 2 procesa solo una tarea en un ciclo y reserva exactamente tres operaciones posibles: plan, ejecución y revisión. Aunque el formato de plan permite varias tareas dependientes, el flujo de esta fase no ejecuta la siguiente ni inicia reparaciones. No se ha probado rotación por rol, reconstrucción de contexto después de muchas sesiones, recuperación de un turno SDK interrumpido en servidor, concurrencia entre escritores ni cancelación remota.

El verificador corre en un subprocess con `-I`, límites de tiempo y hashes, pero eso no es aislamiento de sistema operativo frente a Python malicioso. Antes de aceptar repositorios o código no confiable, debe definirse un sandbox real (por ejemplo, VM/contenedor o usuario restringido) y su política de acceso a archivos/red. Los permisos de roles son presets SDK; tampoco sustituyen ese límite del sistema operativo.

Fase 3 propuesta en `PLAN.md`, todavía no iniciada: política configurable de rotación independiente para supervisor y ejecutor, reconstrucción acotada del contexto desde especificación/plan/decisiones/tareas/resultados, persistencia de la relación entre sesiones y continuación sin repetir trabajo ya completado. Fases posteriores tendrían que abordar reparación acotada, múltiples tareas, reconciliación robusta y evaluación completa de criterios V1.

Preguntas arquitectónicas útiles para la conversación:

1. ¿Cuál es la unidad durable de trabajo: proyecto, tarea, intento o evento? ¿Qué estados y transiciones son válidos?
2. ¿Qué datos constituyen la fuente de verdad para reconstruir contexto al rotar un hilo? ¿Cómo se versionan decisiones, especificación y resúmenes?
3. ¿Qué política inicia rotación por rol (tokens, turnos, tiempo, error) y cómo se conserva linaje sin repetir ejecuciones?
4. ¿Cómo distinguir una operación remota no iniciada, completada, fallida o incierta tras timeout/crash? ¿Qué operaciones son idempotentes?
5. ¿Dónde se ejecuta el código generado y qué límites de OS, filesystem, red, procesos, tiempo y recursos se requieren?
6. ¿La suite externa y el manifiesto se firman/versionan, y quién puede cambiar el número esperado de pruebas?
7. ¿Cuándo el supervisor puede declarar `COMPLETE`, proponer reparación, bloquear o pedir decisión humana? ¿Qué reglas son invariantes de Python?
8. ¿Qué presupuesto y cuotas se controlan por proyecto y por sesión, y cómo se selecciona/escalona un modelo sin cambiar el resultado silenciosamente?
9. ¿Qué garantías de concurrencia, cancelación, auditoría, retención de datos y privacidad se esperan antes de integrar repositorios externos?

## Historial de bloqueos de la demostración

Dos ejecuciones autorizadas se detuvieron antes de inferencia: la primera por un override MCP mal formado; la segunda por intentar reabrir desde otro proceso un hilo SDK vacío que aún no tenía rollout. Ambos casos consumieron cero turnos de modelo y se conservaron como evidencia. Las correcciones fueron sintaxis MCP validada y un worker que crea el hilo, guarda su ID antes del turno y conserva handles durante el ciclo. La ejecución exitosa posterior tuvo autorización explícita y consumió tres turnos. No hubo reintentos automáticos de una demostración bloqueada.

## Fuentes y evidencia

Los informes de instalación y fase dan resultados medidos y límites; los archivos de código muestran la arquitectura efectiva; el reporte JSON y `verified-live-cycle` contienen resultados y evidencia del ciclo. Los nombres de fases anteriores se usan con este significado concreto del historial del proyecto. Para revisar el estado completo de implementación, contrastar este resumen con el código incluido en el ZIP.
