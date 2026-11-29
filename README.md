# Simulador de teoría de juegos
Proyecto 3, Simulación de Sistemas, Unidad III. Python (biblioteca estándar), HTML y CSS; sin dependencias ni JavaScript.

## Publicar desde navegador
1. Descomprimir el ZIP.
2. Crear un repositorio en https://github.com/new (sin archivos iniciales si se prefiere).
3. Usar `uploading an existing file` o `Add file > Upload files`. Arrastrar la carpeta `api` y el archivo `vercel.json` desde dentro de TeoriaJuegosPython (no la carpeta exterior). README.md es opcional. Confirmar `Commit changes`. Debe verse `api/simular.py` y `vercel.json` en la raíz del repositorio.
4. Iniciar sesión en https://vercel.com/new con GitHub. Importar el repositorio. Si pregunta por Framework Preset, elegir Other; Root Directory: raíz (`./`); sin Build Command ni Output Directory personalizados. Pulsar Deploy.
5. Abrir Visit. Si la raíz no carga, probar `/api/simular` en el dominio de Vercel. Ejecutar una simulación con nombres personalizados.

## Uso
Cambiar empresas, estrategias o pagos en pesos enteros. Pulsar Simular y comparar. Se muestran la matriz, los cuatro escenarios, gráficas, ganancias máximas y equilibrios de Nash puros. No hay base de datos; los resultados se generan por solicitud.

## Ejecución local opcional (solo si ya tienes Python)
`python api/simular.py` y abrir http://127.0.0.1:8000. No se necesita pip.

El ejemplo inicial reproduce la matriz del documento de la actividad. Los pagos son hipotéticos, no predicciones de mercado.
