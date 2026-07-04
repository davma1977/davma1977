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
