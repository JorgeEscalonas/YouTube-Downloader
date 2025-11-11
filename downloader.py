import yt_dlp
from typing import Optional, Dict, Any, Callable


def extract_info(url: str, ydl_opts: Dict[str, Any]) -> Dict[str, Any]:
    opts = dict(ydl_opts)
    opts.setdefault('quiet', True)
    # No descargar, sólo extraer metadata
    with yt_dlp.YoutubeDL(opts) as ydl:
        return ydl.extract_info(url, download=False)


def prepare_filename_from_info(info: Dict[str, Any], ydl_opts: Dict[str, Any]) -> str:
    opts = dict(ydl_opts)
    with yt_dlp.YoutubeDL(opts) as ydl:
        return ydl.prepare_filename(info)


def download(url: str, ydl_opts: Dict[str, Any], progress_hook: Optional[Callable] = None) -> None:
    opts = dict(ydl_opts)
    hooks = list(opts.get('progress_hooks', []))
    if progress_hook:
        hooks.append(progress_hook)
    opts['progress_hooks'] = hooks
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])
import yt_dlp
from typing import Optional, Callable, Dict, Any


def extract_info(url: str, opciones: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Extrae la información del video sin descargar.
    Retorna el diccionario `info` que yt-dlp devuelve.
    """
    opts = {**(opciones or {}), 'quiet': True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return info


def prepare_filename_from_info(info: Dict[str, Any], opciones: Optional[Dict[str, Any]] = None) -> str:
    """Prepara el nombre de archivo final a partir del info dict.
    Devuelve la ruta de salida tal como yt-dlp la prepararía.
    """
    with yt_dlp.YoutubeDL(opciones or {}) as ydl:
        return ydl.prepare_filename(info)


def download(url: str, opciones: Optional[Dict[str, Any]] = None, progress_hook: Optional[Callable] = None) -> int:
    """Descarga el recurso usando yt-dlp.
    Si se proporciona progress_hook, se usará para recibir actualizaciones.
    Retorna el código de salida que yt-dlp entrega (0 en éxito normalmente).
    """
    opts = {**(opciones or {})}
    if progress_hook:
        opts['progress_hooks'] = [progress_hook]

    with yt_dlp.YoutubeDL(opts) as ydl:
        return ydl.download([url])
