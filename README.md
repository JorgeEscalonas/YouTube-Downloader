# YouTube Downloader

Este proyecto es una aplicación de escritorio en Python que permite descargar videos y audios de YouTube de manera sencilla, con una interfaz gráfica amigable.

## Características
- Descarga videos de YouTube en diferentes calidades.
- Descarga solo el audio de los videos.
- Interfaz gráfica fácil de usar (GUI).
- Permite elegir la carpeta de destino para las descargas.
- Muestra el progreso de la descarga.

## Requisitos
- Python 3.8 o superior
- Las dependencias listadas en `requirements.txt`

## Instalación
1. Clona este repositorio o descarga los archivos del proyecto.
2. Instala las dependencias ejecutando:
   ```bash
   pip install -r requirements.txt
   ```

## Uso
Ejecuta el archivo `gui.py` para iniciar la aplicación:
```bash
python gui.py
```

Se abrirá una ventana con la interfaz gráfica donde podrás:
- Pegar el enlace del video de YouTube
- Seleccionar la carpeta de destino
- Elegir entre descargar como MP4 (video) o MP3 (audio)
- Ver el progreso de la descarga

## Estructura del Proyecto
- `downloader.py`: Lógica principal para la descarga de videos y audios.
- `gui.py`: Interfaz gráfica de usuario principal.
- `utils.py`: Funciones auxiliares.
- `requirements.txt`: Dependencias del proyecto.

## Notas
- El proyecto utiliza bibliotecas de terceros para la descarga de videos (por ejemplo, `pytube`).
- Asegúrate de tener conexión a internet para descargar los videos.

