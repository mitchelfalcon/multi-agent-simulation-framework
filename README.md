# Ejército de agentes | Guía de ejecución para Manny

**Nailea M. Falcón Triana · Laboratorio de simulación reproducible**

Prueba cómo una orden pasa por cinco agentes, qué ocurre cuando requiere autorización y cuánto podría costar la infraestructura. El panel funciona sin claves, GPU ni llamadas de pago. El siguiente paso del proyecto es medir estas decisiones con tareas reales en un piloto local.

[Inicio](#primer-uso) · [Resultados](#resultados) · [Próxima fase](#fase-2) · [Arquitectura y costos en PDF](referencias/Arquitectura_Manny_Mac.pdf)

## Primer uso

El repositorio es privado. Manny necesita acceso de lectura con su cuenta de GitHub. Puede descargar **Code → Download ZIP**, extraerlo y abrir la carpeta que contiene `simulador.py`. Si prefiere Git, debe ejecutar cada línea por separado en una terminal autenticada para GitHub.

```shell
git clone https://github.com/mitchelfalcon/multi-agent-simulation-framework.git
cd multi-agent-simulation-framework
```

Si ya tiene una copia clonada, puede actualizarla desde su carpeta con `git pull --ff-only`. Si solo quiere probar la interfaz basta abrir `docs/index.html` con doble clic. En la vista de código de GitHub el HTML se muestra como texto.

| Objetivo | Requisito | Cómo empezar |
|---|---|---|
| Probar las decisiones y el presupuesto | Navegador con JavaScript | Abrir el HTML extraído |
| Ejecutar pruebas y servir el panel | Python 3.11+ con venv | Usar el lanzador de Windows o Linux |
| Verificar datos y regenerar gráficas | El mismo Python | Ejecutar `graficas.py` |
| Contrastar motores | Opcional, C++17 o Node.js 22+ | Ver las pruebas al final |

**El entorno virtual se crea en cada equipo.** Git excluye `.venv-win` y `.venv-wsl`. Los lanzadores reutilizan el entorno correspondiente si ya existe. Invocan directamente su intérprete, de modo que no hace falta activar la terminal ni instalar dependencias con pip.

## Entorno reproducible

Usa una terminal en la carpeta que contiene simulador.py. Elige una ruta. Python 3.11 o posterior, con venv, es suficiente. Los lanzadores crean entornos distintos y sin pip porque no hay paquetes externos. No copies la carpeta de entorno a otra computadora.

### Windows PowerShell

    py -3 --version
    .\iniciar.ps1

Si PowerShell restringe archivos .ps1, puedes ejecutar los mismos pasos sin cambiar las políticas del equipo. Si tu instalación reconoce python en vez de py, sustituye py -3 por python.

    py -3 -m venv --without-pip .venv-win
    .\.venv-win\Scripts\python.exe -m unittest discover -s tests -v
    .\.venv-win\Scripts\python.exe simulador.py --serve

### Kali Linux en WSL

Si extrajiste en Descargas de Windows, ajusta el usuario y la carpeta. También puedes trabajar en tu directorio personal de Kali.

    cd "/mnt/c/Users/TU_USUARIO/Downloads/multi-agent-simulation-framework-main"
    python3 --version
    bash iniciar.sh

Si te falta Python o venv en Kali, instala únicamente lo necesario con tu gestor de paquetes.

    sudo apt update
    sudo apt install python3 python3-venv

En ambos casos abre http://127.0.0.1:8000/ desde el navegador de Windows. Deja la terminal abierta y usa Ctrl+C para detener el servidor. Si el puerto está ocupado usa bash iniciar.sh 8080 o .\iniciar.ps1 -Port 8080. Si WSL no reenvía localhost puedes abrir docs/index.html directamente. El servidor solo sirve docs en la interfaz local.

## Abrir en un minuto

1. Extrae el ZIP completo. Abre **docs/index.html** en Edge, Firefox o Chrome con JavaScript activo. La vista de código de GitHub y algunos visores de archivos no ejecutan JavaScript.
2. En **Inicio rápido**, pulsa **Revisión humana**. Tras unos cinco segundos, la tarjeta espera tu decisión. Aprueba o rechaza y compara el estado y el JSON. Prueba Prototipo y Bloqueo. Para comparar la espera circular con el acceso por turnos usa el control de semáforo en la escena de los filósofos.
3. En **Requerimientos y Costos** elige el nivel 2 y luego ajusta 600 tareas y 85 % local. Cada nivel carga sus propios valores iniciales. El resultado esperado es 17–36 USD al mes, 204–432 al año y unas 90 tareas externas.
4. En **Árbol Montecarlo**, selecciona VPS, semilla 42 y 2,000 corridas. Descarga el JSON de la última corrida y compara con ejemplos/base.json. Si cambias de rama se recalculan 500 corridas. Vuelve a pulsar 2,000 para comparar en igualdad de condiciones.

## Resultados

La ejecución de referencia usa **600 tareas al mes, 85 % local, semilla 42 y un millón de sorteos por perfil**. Las 600 tareas alimentan la calculadora. El millón de sorteos estima frecuencias a partir de probabilidades fijadas de antemano.

![Distribución de resultados simulados. Éxito local 81.9945 %, VPS 91.0230 % y nube 95.0329 %.](docs/figuras/resultados.svg)

| Perfil | Éxitos | Ajustes | Excesos | USD al mes | USD al año |
|---|---:|---:|---:|---:|---:|
| Local | 819,945 | 130,384 | 49,671 | 0–5 | 0–60 |
| VPS híbrido | 910,230 | 59,854 | 29,916 | 17–36 | 204–432 |
| Nube | 950,329 | 29,868 | 19,803 | 584–964 | 7,008–11,568 |

### ¿Qué demuestra aumentar el número de sorteos?

![Mapa de calor de desviaciones en puntos porcentuales para cinco tamaños de muestra.](docs/figuras/convergencia.svg)

En el VPS se configuró un 91 % de éxito. La corrida de un millón dio 91.0230 %, una diferencia de +0.0230 puntos porcentuales. Con 500 sorteos la diferencia fue cero por coincidencia. Una muestra más grande puede acercarse al objetivo sin que la mejora sea uniforme. Los puntos del gráfico usan la misma secuencia truncada a distintas longitudes.

Las tres ramas comparten semilla y secuencia. Los conteos permiten verificar la implementación. La tasa de éxito de un servicio desplegado sigue pendiente de medición.

### ¿Qué cambia si aumenta la demanda?

![Rangos del VPS para 600, 3,000 y 10,000 tareas mensuales.](docs/figuras/costos.svg)

Con 600 tareas, unas 510 se resolverían localmente y 90 pasarían a un servicio externo. Si Manny fija un presupuesto de 45 USD mensuales, el extremo superior de la estimación para 3,000 tareas queda a un dólar del límite. A 10,000 tareas podría superarlo en 22 USD. Son escenarios de planificación sujetos a tarifas y consumo reales.

### Reproducir la evidencia de un millón

Desde la raíz, detén el servidor con Ctrl+C o abre otra terminal. Elige **solo el bloque de tu sistema** y ejecuta cada línea por separado. La primera genera un informe nuevo sin modificar los originales. La segunda comprueba las huellas de los archivos originales, contrasta sus conteos con otra ejecución de Python y regenera los tres SVG.

**Windows PowerShell**

```powershell
.\.venv-win\Scripts\python.exe simulador.py --tasks 600 --local 85 --trials 1000000 --seed 42 --decision approve --out resultado.json
.\.venv-win\Scripts\python.exe graficas.py
```

**Kali en WSL o Linux**

```bash
.venv-wsl/bin/python simulador.py --tasks 600 --local 85 --trials 1000000 --seed 42 --decision approve --out resultado.json
.venv-wsl/bin/python graficas.py
```

Se espera el mensaje `OK | SHA-256, CSV, JSON y réplica Python | 3 SVG generados`. El verificador usa los nombres de archivo y funciona aunque cambie la ruta de Windows. Git conserva los bytes en `resultados/`. Evita volver a guardar los originales en Excel porque cambiaría la huella.

[CSV de C++](resultados/montecarlo_1M.csv) · [JSON de Python](resultados/simulacion_1M.json) · [Manifiesto SHA-256](resultados/SHA256.csv) · [Generador de gráficas](graficas.py)

## Fase 2

### Piloto local con inferencia y revisión humana

**Decisión que debe resolver el piloto:** ¿puede el equipo de Manny procesar su carga habitual con calidad y costo aceptables, o necesita un VPS para operar cuando la computadora esté apagada?

| Paso propuesto | Trabajo | Evidencia para avanzar |
|---|---|---|
| 1. Definir una línea base | Manny selecciona tareas anonimizadas con resultados esperados y fija límites de latencia y gasto. Separar casos seguros, ambiguos y bloqueados. | Conjunto versionado, criterios de acierto y umbrales acordados antes de medir. |
| 2. Probar inferencia local | Conectar A2 a Ollama con un modelo pequeño. Validar campos de salida y conservar la simulación como modo de prueba. | Registrar versión del modelo, hardware, tiempo, memoria y errores de formato. |
| 3. Verificar el control de acciones | Probar A4 y A5 con herramientas de prueba aisladas. Ensayar aprobación, rechazo, falta de recursos, reinicio y eventos repetidos. | Cero acciones sin autorización, cero duplicados y recuperación de las decisiones pendientes. |
| 4. Medir la carga | Comparar el piloto local con un VPS solo si hace falta continuidad. Usar las mismas tareas y medir llamadas, tokens y reintentos. | Informe con aciertos frente a respuestas esperadas, latencia p95, costo por tarea completada y fallos por etapa. |
| 5. Decidir el despliegue | Comparar mediciones y presupuesto. Integrar Hermes, MCP y avisos en un entorno de prueba cuando se cumplan los criterios anteriores. | Decisión documentada de seguir local, probar un VPS o ajustar el diseño. |

La latencia p95 es el tiempo dentro del cual termina el 95 % de las tareas medidas. Para calcular el costo por tarea completada, divide el gasto operativo del período entre las tareas completadas en ese período y reporta aparte los fallos y las pausas.

## Ejemplo breve de 2,000 sorteos

Con el servidor detenido o desde otra terminal en la misma carpeta, usa el comando correspondiente.

    .\.venv-win\Scripts\python.exe simulador.py --tasks 600 --local 85 --seed 42 --trials 2000 --decision approve --out resultado.json

    .venv-wsl/bin/python simulador.py --tasks 600 --local 85 --seed 42 --trials 2000 --decision approve --out resultado.json

Para reproducir ejemplos/base.json usa --decision wait. También existe reject. La decisión solo cambia el caso sujeto a revisión. Cada ejecución crea tres recorridos con cinco agentes y colas asyncio. La web y la consola son implementaciones independientes. No comparten una sesión. Elimina --out resultado.json para mostrar los resultados en consola.

## Comprobación opcional con C++ y Node.js

C++17 solo replica Monte Carlo. En Developer PowerShell con MSVC y las herramientas de C++ instaladas usa

    cl /std:c++17 /EHsc montecarlo.cpp /Fe:montecarlo.exe
    .\montecarlo.exe 2000 42

En Kali con g++ usa

    g++ -std=c++17 -O2 montecarlo.cpp -o montecarlo
    ./montecarlo 2000 42

Con Node.js 22 o superior, ejecuta la prueba del JavaScript con reloj y DOM simulados.

    node tests/web.cjs

## Cómo interpretar los resultados

| Rama | Éxito / ajuste / exceso supuestos | Conteos con semilla 42 y 2,000 sorteos |
|---|---|---|
| Local | 82 / 13 / 5 % | 1634 / 247 / 119 |
| VPS | 91 / 6 / 3 % | 1816 / 111 / 73 |
| Distribuida | 95 / 3 / 2 % | 1881 / 70 / 49 |

Cada rama reutiliza la misma secuencia de números para facilitar comparaciones. Estado inicial igual a la semilla entera entre 0 y 4294967295. En cada paso se calcula (1664525 × estado + 1013904223) módulo 2³² y se divide por 2³². Los dos umbrales acumulados asignan cada resultado. El exceso cuenta eventos, sin asignarles un importe. Las probabilidades son supuestos del ejemplo y no predicen la disponibilidad real.

Para N tareas al mes y f = (100 − porcentaje local) / 100, redondea cada extremo al dólar más cercano, con medios hacia arriba. L es el mínimo ya redondeado.

| Perfil | Mínimo | Máximo |
|---|---|---|
| Local | N × f × 0.002 | mayor entre 5 y L + 5 + N × 0.0004 |
| VPS | 15 + N / 1000 × 1.4 + f × 10 | L + 18 + N / 1000 × 1.8 |
| Distribuido | 500 + N / 1000 × 28 + f × 450 | L × 1.65 |

Las tarjetas de referencia muestran presupuestos orientativos. La calculadora aplica las fórmulas anteriores. El selector de concurrencia describe la arquitectura, sin factor de precio. Los PDF en referencias detallan supuestos, hardware y partidas. Los importes no son cotizaciones de proveedores.

## Alcance

El panel representa Ollama, Hermes, MCP, FastAPI, eventos, webhooks y scripts mediante datos simulados. No llama modelos, ejecuta órdenes externas ni genera gastos de API. El modo de bloqueo ilustra el concepto sin bloquear el equipo. El entorno de producción descrito en los PDF requeriría implementar esas integraciones y validar la política de aprobación. No se necesitan para esta demostración.
