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

## Nota sobre este entorno de desarrollo

Este script se ha escrito y revisado en un entorno remoto (Claude Code on the
web) cuya política de red bloquea las conexiones salientes a `youtube.com`,
`googlevideo.com` e `i.ytimg.com` — se comprobó con `curl`, con la API interna
de YouTube y con `yt-dlp` directamente, y las tres vías reciben un 403 del
proxy del entorno. Por eso el script no se ha podido ejecutar en vivo desde
aquí contra un canal real. La lógica está verificada contra la superficie real
de la librería `youtube-transcript-api` 1.2.4 instalada, pero conviene
probarlo una vez en una máquina con salida normal a Internet (tu equipo, u
otro entorno con la política de red más permisiva) antes de darlo por bueno.
