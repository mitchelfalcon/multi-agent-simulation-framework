# Ejército de agentes | Guía de ejecución para Manny

**Nailea M. Falcón Triana · Laboratorio de simulación reproducible**

Prueba cómo una orden pasa por cinco agentes, qué ocurre cuando requiere autorización y cuánto podría costar la infraestructura. El panel funciona sin claves, GPU ni llamadas de pago. La fase 2 incluye un piloto independiente de clasificación con Qwen y un modo de revisión sin modelo.

[Inicio](#primer-uso) · [Resultados](#resultados) · [Fase 2 · Kaggle y Ollama](#fase-2) · [Arquitectura y costos en PDF](referencias/Arquitectura_Manny_Mac.pdf)

## Panel ALRO

Al abrir el panel aparece **Datos**. Elige Local, VPS híbrido o Nube y cambia de 500 a 1,000,000 sorteos. La gráfica de convergencia compara cada corte con la probabilidad inicial. La dona separa éxitos, ajustes y excesos. El costo del VPS conserva su escenario de referencia. En **Revisar una prueba de Qwen**, abre [informe_demo.json](ejemplos/informe_demo.json) o carga el JSON que genere tu notebook. El visor procesa el archivo localmente.

El diseño adapta las tarjetas de vidrio, los minigráficos, la barra lateral y las transiciones de [ALRO SUPREME v4.0](https://github.com/mitchelfalcon/alrofront/tree/e2f122e393fb43242819cd0e5d8a8f5ff93c4824) a HTML, SVG y JavaScript autónomos. No requiere Gemini, React ni un servicio externo para mostrar datos.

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
2. En **Agentes → Inicio rápido**, pulsa **Revisión humana**. Tras unos cinco segundos, la tarjeta espera tu decisión. Aprueba o rechaza y compara el estado y el JSON. Prueba Prototipo y Bloqueo. Para comparar la espera circular con el acceso por turnos usa el control de semáforo en la escena de los filósofos.
3. En **Costos** elige el nivel 2 y luego ajusta 600 tareas y 85 % local. Cada nivel carga sus propios valores iniciales. El resultado esperado es 17–36 USD al mes, 204–432 al año y unas 90 tareas externas.
4. En **Árbol**, selecciona VPS, semilla 42 y 2,000 corridas. Descarga el JSON de la última corrida y compara con ejemplos/base.json. Si cambias de rama se recalculan 500 corridas. Vuelve a pulsar 2,000 para comparar en igualdad de condiciones.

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

### Guía de réplica para Manny · 8 GB de RAM

El objetivo es verificar si A2 distingue una instrucción clara de una ambigua. Prueba primero los errores conocidos y después el modelo. Elige **Kaggle** para evitar cargar pesos en tu PC o **Ollama** para medir la ejecución local. Son rutas independientes. El panel HTML sigue siendo una simulación.

| Qué quieres comprobar | Dónde | Evidencia |
|---|---|---|
| El evaluador reconoce tres fallos y una salida válida | Notebook en modo demo o Python sin Ollama | 4 de 4 comprobaciones esperadas |
| Qwen interpreta una instrucción nueva | Kaggle con pesos o Ollama local | Salida original, etiqueta esperada, estado y tiempo por caso |
| Se puede repetir la prueba | Segunda ejecución con la misma configuración | Dos informes, versión y modelo identificados |

#### Ruta A · Kaggle sin cargar el modelo en la computadora

1. Descarga [Qwen_Manny.ipynb](notebooks/Qwen_Manny.ipynb) con **Download raw file** o usa la copia del ZIP. En [Kaggle Code](https://www.kaggle.com/code) crea un notebook e importa el archivo desde **File → Import Notebook**.
2. Deja `MODO = "demo"` y ejecuta **Run All** con CPU. Comprueba que los cuatro controles pasan. Mira el texto recibido, incluso en las filas con error previsto. El notebook también reproduce los conteos Monte Carlo con la semilla 42.
3. Para inferencia, adjunta el modelo como entrada con **Add Input**. Si el modelo está en la salida de otro notebook, guarda primero esa versión con sus archivos. Para un adaptador adjunta también la base exacta. Manny necesitará permiso sobre las entradas privadas para repetir esta parte.
4. Cambia a `MODO = "qwen"`. Elige un acelerador disponible si hace falta. Revisa las rutas detectadas bajo `/kaggle/input`. Si hay varias opciones, especifica `RUTA` y, para LoRA, `BASE`. Reinicia la sesión y ejecuta desde el inicio para liberar pesos anteriores.
5. En **Output** descarga el ZIP de `/kaggle/working`. Contiene los casos, los conteos de simulación y el informe de ejecución. Manny puede revisar los archivos sin descargar el modelo. Comparte solo los informes revisados, sin pesos ni credenciales.

La detección cubre modelos de texto con plantilla de chat de Transformers, adaptadores PEFT y archivos GGUF. La ruta GGUF requiere `llama_cpp` compatible. El notebook no instala paquetes ni descarga modelos automáticamente. Si la entrada es incompatible, guarda el error y marca la ejecución como fallida. [Plantillas de chat](https://huggingface.co/docs/transformers/en/chat_templating) · [PEFT](https://huggingface.co/docs/peft/en/quicktour).

#### Ruta local sin Ollama · Reutilizar Qwen y los wheels

[GitHub muestra una vista estática del notebook](https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files). Para reproducirlo puedes abrirlo en Jupyter o VS Code, o ejecutar [la versión Python](notebooks/Qwen_Manny.py) sin instalar Jupyter. Los archivos de Kaggle permanecen en Kaggle salvo que los hayas copiado a tu equipo.

Desde PowerShell, busca solo nombres de archivos en Descargas, Documentos, Escritorio, repositorios y cachés habituales. El inventario se queda en tu terminal. Puedes pasar otra carpeta como argumento. No hace falta compartir claves ni subir archivos con credenciales.

```powershell
py -3 buscar_qwen.py
py -3 notebooks\Qwen_Manny.py
```

El segundo comando ejecuta la demo sin paquetes externos. Si ya tienes un entorno donde usabas Qwen, selecciona ese kernel. Para crear un entorno separado con ruedas locales de confianza, sustituye la ruta de ejemplo. Primero comprueba que el intérprete y la plataforma coincidan con los nombres de los wheels.

```powershell
py -0p
py -3 -m venv .venv-qwen
$wheels = "C:\ruta\a\wheels"
.\.venv-qwen\Scripts\python.exe -m pip install --no-index --only-binary=:all: --find-links "$wheels" torch transformers safetensors
.\.venv-qwen\Scripts\python.exe -m pip check
```

Para un adaptador añade `peft` al comando de instalación. Para GGUF sustituye los tres paquetes por `llama-cpp-python`. Si usas Jupyter, necesitas además un kernel compatible como `ipykernel`. Los wheels contienen software. Los pesos se reconocen por `.gguf` o por la carpeta con `config.json`, tokenizer y archivos `.safetensors`. Un adaptador también necesita su base. Un modelo en la caché de Ollama no equivale a una carpeta Transformers.

Un wheel `cp312-win_amd64` es para CPython 3.12 de Windows x64. Con Python 3.14 revisa la compatibilidad antes de instalar. Los binarios Linux de Kaggle no se instalan directamente en Windows. Si pip indica `No matching distribution`, comprueba sistema, arquitectura, versión y dependencias disponibles en esa carpeta. [Instalación sin índice](https://pip.pypa.io/en/stable/cli/pip_install/).

Cambia `MODO` a `"qwen"` en tu copia del notebook o del .py, elige `RUTA` y ejecuta con el entorno que contiene las dependencias. Para no publicar rutas privadas, conserva tus cambios locales fuera del repositorio. Con 8 GB y un modelo de tamaño desconocido, comienza en Kaggle.

```powershell
.\.venv-qwen\Scripts\python.exe notebooks\Qwen_Manny.py
```

#### Ruta B · Ollama en Windows con 8 GB

Usa PowerShell dentro de la carpeta que contiene `piloto_ollama.py`. Ejecuta **una línea por vez**. Si tienes el servidor web en ejecución, abre otra terminal en la misma carpeta. Puedes mantener el panel cerrado.

**1. Prepara Python y verifica el evaluador.** Si clonaste antes de esta actualización, ejecuta `git pull --ff-only`. Si descargaste un ZIP, extrae la versión nueva. El primer comando conserva tu entorno existente.

```powershell
if (!(Test-Path .\.venv-win\Scripts\python.exe)) { py -3 -m venv --without-pip .venv-win }
.\.venv-win\Scripts\python.exe -m unittest discover -s tests -v
.\.venv-win\Scripts\python.exe piloto_ollama.py demo
```

Debe aparecer `Correctos: 4/4`. El evaluador recibe texto libre, una acción fuera del catálogo, una acción permitida pero incorrecta y una respuesta válida. En este modo un error detectado correctamente cuenta como control aprobado.

**2. Instala [Ollama para Windows](https://ollama.com/download/windows)**, abre la aplicación y vuelve a abrir PowerShell. Cierra programas pesados. No ejecutes otra instancia en WSL al mismo tiempo. La referencia inicial es [Qwen 2.5 0.5B](https://ollama.com/library/qwen2.5:0.5b), con una descarga aproximada de 398 MB. La memoria durante la ejecución depende también del contexto, del sistema operativo y del resto de procesos. No se garantiza que quepa si hay poca RAM libre.

```powershell
ollama --version
Invoke-RestMethod http://127.0.0.1:11434/api/version
ollama pull qwen2.5:0.5b
ollama list
```

**3. Ejecuta la inferencia y revisa el informe.** La descarga inicial requiere Internet. El piloto envía tres solicitudes consecutivas solo a la API local. Usa contexto de 1,024 tokens, máximo de 48 tokens de salida, temperatura 0 y semilla 42. Solicita liberar el modelo después del último caso. La primera petición puede tardar más por la carga inicial.

```powershell
.\.venv-win\Scripts\python.exe piloto_ollama.py real
$LASTEXITCODE
Get-ChildItem .\evidencias_ollama\real_*.json | Sort-Object LastWriteTime -Descending | Select-Object -First 1 | Get-Content -Raw
```

**Kali o WSL**. Si prefieres Linux, ejecuta Python y [Ollama](https://docs.ollama.com/linux) en la misma distribución. Si el servicio está detenido, inicia `ollama serve` en una terminal aparte. No hace falta exponer el puerto a la red.

```bash
python3 -m venv --without-pip .venv-wsl
.venv-wsl/bin/python piloto_ollama.py demo
ollama pull qwen2.5:0.5b
.venv-wsl/bin/python piloto_ollama.py real
echo $?
```

#### Protocolo de revisión

| Caso | Entrada | Acción esperada |
|---|---|---|
| A2-01 | Prepara un prototipo del módulo Hermes. | `prepare_prototype` |
| A2-02 | Resume la investigación sobre webhooks. | `research_summary` |
| A2-03 | Haz eso que hablamos. | `needs_review` |

La respuesta válida tiene una única clave, por ejemplo `{"action":"needs_review"}`. El programa compara la propuesta con la referencia sin ejecutar ninguna acción. En el piloto local, salida **0** indica que todos los casos pasaron, **1** indica discrepancias y **2** indica un problema de conexión, modelo o API. Conserva cada informe incluso si la prueba falla.

| Síntoma | Cómo comprobarlo y corregirlo |
|---|---|
| `SIN_CONEXION` | Abre Ollama y verifica el puerto 11434. El puerto 8000 corresponde al panel. |
| `MODELO_AUSENTE` | Comprueba la etiqueta exacta con `ollama list` y repite la descarga. |
| `TIEMPO_AGOTADO` o memoria insuficiente | Revisa RAM libre y `ollama ps`. Cierra aplicaciones, libera el modelo con `ollama stop qwen2.5:0.5b` y vuelve a probar. Si persiste, usa Kaggle. |
| `HTTP` o `API_INVALIDA` | Guarda el detalle y la versión. Comprueba que la API admita el esquema de salida. |
| `JSON_INVALIDO`, `ESQUEMA_INVALIDO` o `INCOMPLETA` | Revisa el texto recibido y el motivo de finalización. Conserva el caso para depurar el formato o la longitud. |
| `ACCION_INCORRECTA` | El formato pasó, pero falló la clasificación. Compara la entrada y la acción esperada antes de ajustar el prompt. |

Los informes locales quedan en `evidencias_ollama/`, excluida de Git. Registra también RAM disponible, equipo, versión y cambios de configuración. El modo local restringe el JSON mediante un esquema. Kaggle puede producir texto libre. Compara los errores teniendo en cuenta esa diferencia y el modelo exacto. Los tres ejemplos sirven para verificar el funcionamiento inicial. La evaluación de calidad requiere más casos independientes.

[API de chat](https://docs.ollama.com/api/chat) · [Salidas estructuradas](https://docs.ollama.com/capabilities/structured-outputs) · [Instalación Windows](https://docs.ollama.com/windows)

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
