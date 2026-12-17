# Ejército de agentes · Laboratorio para Manny Mac

Simulación local de la arquitectura de Nailea M. Falcón Triana. Incluye un panel interactivo en español, un simulador Python por consola y una réplica opcional de Monte Carlo en C++17. Todos los cálculos se pueden hacer sin Internet, cuentas, claves ni GPU.

## Abrir en un minuto

1. Extrae el ZIP completo. Abre **docs/index.html** en Edge, Firefox o Chrome con JavaScript activo. La vista de código de GitHub y algunos visores de archivos no ejecutan JavaScript.
2. En **Inicio rápido**, pulsa **Revisión humana**. Tras unos cinco segundos, la tarjeta espera tu decisión. Aprueba o rechaza y compara el estado y el JSON. Prueba Prototipo y Bloqueo. Para comparar la espera circular con el acceso por turnos usa el control de semáforo en la escena de los filósofos.
3. En **Requerimientos y Costos** elige el nivel 2 y luego ajusta 600 tareas y 85 % local. Cada nivel carga sus propios valores iniciales. El resultado esperado es 17–36 USD al mes, 204–432 al año y unas 90 tareas externas.
4. En **Árbol Montecarlo**, selecciona VPS, semilla 42 y 2,000 corridas. Descarga el JSON de la última corrida y compara con ejemplos/base.json. Si cambias de rama se recalculan 500 corridas. Vuelve a pulsar 2,000 para comparar en igualdad de condiciones.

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

    cd "/mnt/c/Users/TU_USUARIO/Downloads/agentes"
    python3 --version
    bash iniciar.sh

Si te falta Python o venv en Kali, instala únicamente lo necesario con tu gestor de paquetes.

    sudo apt update
    sudo apt install python3 python3-venv

En ambos casos abre http://127.0.0.1:8000/ desde el navegador de Windows. Deja la terminal abierta y usa Ctrl+C para detener el servidor. Si el puerto está ocupado usa bash iniciar.sh 8080 o .\iniciar.ps1 -Port 8080. Si WSL no reenvía localhost puedes abrir docs/index.html directamente. El servidor solo sirve docs en la interfaz local.

## Ejecutar por consola y guardar resultados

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

## Subir a GitHub y replicar

Crea un repositorio vacío en GitHub, preferentemente privado si los PDF contienen información que no deseas divulgar. Revisa referencias antes de publicar. Desde la raíz del proyecto, con Git configurado, cambia TU_USUARIO por el nombre real.

    git init -b main
    git add .
    git status
    git commit -m "Laboratorio reproducible de agentes y Monte Carlo"
    git remote add origin https://github.com/TU_USUARIO/agentes.git
    git push -u origin main

Si el repositorio es privado, concede acceso a Manny. En su computadora podrá ejecutar

    git clone https://github.com/TU_USUARIO/agentes.git
    cd agentes

Después puede abrir docs/index.html o elegir su lanzador. La carpeta .github/workflows incluye pruebas de Python y JavaScript para Windows y Linux, además de C++ en Linux. La ejecución remota depende de la configuración de GitHub Actions. No subas entornos, claves ni ejecutables.
