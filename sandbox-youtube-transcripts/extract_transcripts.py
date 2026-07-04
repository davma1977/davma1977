#!/usr/bin/env python3
"""Descarga las transcripciones de todos los vídeos de un canal de YouTube.

No usa la YouTube Data API (sin API key ni cuota): usa yt-dlp para listar los
vídeos del canal y youtube-transcript-api para leer las transcripciones que
YouTube ya genera para cada vídeo (manuales o automáticas).
"""

import argparse
import json
import re
from pathlib import Path

import yt_dlp
from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)


def sanitize_filename(name: str, max_length: int = 150) -> str:
    name = re.sub(r'[\\/*?:"<>|]', "_", name).strip()
    return name[:max_length] or "sin_titulo"


def list_channel_videos(channel_url: str) -> list[dict]:
    """Devuelve [{'id': ..., 'title': ...}, ...] para todos los vídeos de un canal."""
    url = channel_url.rstrip("/")
    if not url.endswith(("/videos", "/streams", "/shorts")):
        url += "/videos"

    ydl_opts = {
        "quiet": True,
        "extract_flat": "in_playlist",
        "skip_download": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    videos = []
    for entry in info.get("entries", []) or []:
        if entry and entry.get("id"):
            videos.append({"id": entry["id"], "title": entry.get("title") or entry["id"]})
    return videos


def get_transcript_text(api: YouTubeTranscriptApi, video_id: str, languages: list[str]):
    """Intenta obtener la transcripción en el primer idioma disponible de `languages`.

    Si no existe en ninguno de esos idiomas, coge la primera transcripción
    disponible (en cualquier idioma) y la traduce al primero de `languages`.
    Devuelve (idioma_usado, texto) o None si el vídeo no tiene transcripción.
    """
    try:
        transcript_list = api.list(video_id)
    except (TranscriptsDisabled, VideoUnavailable, NoTranscriptFound):
        return None

    try:
        transcript = transcript_list.find_transcript(languages)
    except NoTranscriptFound:
        candidates = list(transcript_list)
        if not candidates:
            return None
        transcript = candidates[0]
        for candidate in candidates:
            if candidate.is_translatable:
                try:
                    transcript = candidate.translate(languages[0])
                    break
                except Exception:
                    continue

    fetched = transcript.fetch()
    text = "\n".join(snippet.text for snippet in fetched)
    return fetched.language_code, text


def main():
    parser = argparse.ArgumentParser(
        description="Descarga las transcripciones de todos los vídeos de un canal de YouTube."
    )
    parser.add_argument("channel", help="URL o @handle del canal de YouTube")
    parser.add_argument(
        "-o", "--output", default="transcripts", help="Carpeta de salida (por defecto: transcripts/)"
    )
    parser.add_argument(
        "-l",
        "--languages",
        default="es,en",
        help="Idiomas preferidos separados por coma, en orden de preferencia (por defecto: es,en)",
    )
    parser.add_argument(
        "--limit", type=int, default=None, help="Número máximo de vídeos a procesar (útil para probar)"
    )
    args = parser.parse_args()

    languages = [lang.strip() for lang in args.languages.split(",") if lang.strip()]
    channel_url = args.channel
    if channel_url.startswith("@"):
        channel_url = f"https://www.youtube.com/{channel_url}"

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Buscando vídeos en: {channel_url}")
    try:
        videos = list_channel_videos(channel_url)
    except Exception as exc:
        print(f"Error al listar los vídeos del canal: {exc}")
        raise SystemExit(1)
    if args.limit:
        videos = videos[: args.limit]
    print(f"Encontrados {len(videos)} vídeos.")

    api = YouTubeTranscriptApi()
    resumen = []
    for i, video in enumerate(videos, 1):
        video_id, title = video["id"], video["title"]
        print(f"[{i}/{len(videos)}] {title} ({video_id})")
        try:
            result = get_transcript_text(api, video_id, languages)
        except Exception as exc:
            print(f"  -> error: {exc}")
            resumen.append({"id": video_id, "title": title, "status": "error", "error": str(exc)})
            continue

        if result is None:
            print("  -> sin transcripción disponible")
            resumen.append({"id": video_id, "title": title, "status": "sin_transcripcion"})
            continue

        idioma, texto = result
        filename = sanitize_filename(f"{title}_{video_id}") + ".txt"
        (out_dir / filename).write_text(texto, encoding="utf-8")
        print(f"  -> guardada ({idioma}): {filename}")
        resumen.append(
            {"id": video_id, "title": title, "status": "ok", "idioma": idioma, "archivo": filename}
        )

    (out_dir / "_resumen.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    ok = sum(1 for r in resumen if r["status"] == "ok")
    print(f"\nHecho: {ok}/{len(videos)} transcripciones guardadas en {out_dir}/")


if __name__ == "__main__":
    main()
