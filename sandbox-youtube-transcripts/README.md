# sandbox-youtube-transcripts

Descarga las transcripciones (subtítulos) de todos los vídeos de un canal de YouTube,
sin usar la YouTube Data API ni ninguna API key. Usa:

- [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) para listar los vídeos de un canal.
- [`youtube-transcript-api`](https://github.com/jdepoix/youtube-transcript-api) para leer
  la transcripción que YouTube ya genera para cada vídeo (manual o automática).

## Uso

```bash
pip install -r requirements.txt

python extract_transcripts.py "https://www.youtube.com/@nombre_del_canal" \
  -o transcripts \
  -l es,en \
  --limit 5   # opcional, para probar con pocos vídeos primero
```

Genera un `.txt` por vídeo dentro de `transcripts/` y un `_resumen.json` con el
estado de cada vídeo (`ok`, `sin_transcripcion` o `error`).

## Limitación conocida

Solo funciona si el vídeo tiene transcripción visible en YouTube (manual o
generada automáticamente). Si el canal las tiene desactivadas, no hay nada que
extraer para ese vídeo — aparecerá como `sin_transcripcion` en el resumen.

## Nota sobre pruebas en vivo

Probado en vivo contra el canal real `@GoogleDevelopers`: listado de vídeos,
descarga de transcripción en el idioma nativo del vídeo y generación de
`_resumen.json` funcionan correctamente.

El único punto flojo detectado es el *fallback* de traducción (cuando el
vídeo no tiene transcripción en ninguno de los idiomas pedidos con `-l` y
hay que traducirla): YouTube bloquea ese endpoint de forma intermitente para
IPs de proveedores cloud (`IpBlocked`, ver la sección ["Working around IP
bans"](https://github.com/jdepoix/youtube-transcript-api?tab=readme-ov-file#working-around-ip-bans-requestblocked-or-ipblocked-exception)
de `youtube-transcript-api`). No es un fallo del script — ya se captura como
error por vídeo sin detener el resto del proceso —, pero si ejecutas el
script desde una IP de nube y usas `-l` con un idioma que no es nativo del
vídeo, espera que algunos vídeos salgan como `error` en `_resumen.json` y
conviene reintentar esos IDs más tarde.

## Ejecutarlo a diario en tu propio ordenador (Windows)

Para que corra solo, todos los días, desde tu equipo (no desde un entorno
remoto/cloud, para evitar el bloqueo de IP mencionado arriba):

1. Instala [Python 3.11+](https://www.python.org/downloads/) marcando la
   opción "Add python.exe to PATH" en el instalador.
2. Clona o descarga este repo en tu equipo y abre una terminal (CMD o
   PowerShell) en la carpeta `sandbox-youtube-transcripts`.
3. Instala las dependencias una vez:
   ```
   pip install -r requirements.txt
   ```
4. Edita `run_daily.bat` y cambia `@nombre_del_canal` por el `@handle` del
   canal que quieras seguir (y los idiomas en `LANGUAGES` si lo necesitas).
5. Pruébalo a mano una vez para confirmar que funciona:
   ```
   run_daily.bat
   ```
   Debería crear `transcripts\` y `run_log.txt` en esta misma carpeta.
6. Regístralo en el Programador de tareas de Windows para que se ejecute
   todos los días a las 08:00 (ajusta la ruta a la tuya):
   ```
   schtasks /create /tn "YouTubeTranscripts" /tr "C:\ruta\completa\sandbox-youtube-transcripts\run_daily.bat" /sc daily /st 08:00
   ```
   También puedes hacerlo desde la interfaz gráfica: abre "Programador de
   tareas" → "Crear tarea básica" → desencadenador diario → acción
   "Iniciar un programa" → selecciona `run_daily.bat`.

Cada ejecución añade una línea de inicio/fin a `run_log.txt` (con el código
de salida) y actualiza `transcripts\_resumen.json` con el estado de cada
vídeo, así que puedes revisar de un vistazo si algo falló ese día.
