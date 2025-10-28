YT-MP3 Downloader (Descargador YouTube a MP3)

Una sencilla y moderna aplicación de escritorio para descargar múltiples canciones de YouTube en formato MP3.

¿Qué problema resuelve?

Muchas veces, descargar canciones de YouTube es un proceso manual y lento (enlace por enlace). Además, al usar la opción "Copiar URL del video" en YouTube, muchos descargadores detectan la lista de reproducción (autogenerada o no) y descargan cientos de videos en lugar de la única canción deseada.

Esta aplicación soluciona ambos problemas: permite el procesamiento por lotes (múltiples enlaces a la vez) y está configurada para ignorar las playlists, descargando únicamente el video individual de cada enlace.

Características

Descarga por Lotes: Pega múltiples enlaces (uno por línea) y descárgalos todos con un solo clic.

Conversión a MP3: Extrae el audio y lo convierte a formato MP3 de alta calidad (192kbps).

Anti-Playlists: Ignora de forma inteligente los parámetros &list= en las URLs, descargando solo el video que quieres.

Interfaz Moderna: Una GUI limpia y fácil de usar construida con CustomTkinter (modo oscuro).

Selector de Carpeta: Interfaz gráfica para elegir fácilmente dónde guardar tus archivos.

Menú Contextual: Funcionalidad completa de clic derecho (Cortar, Copiar, Pegar) en la caja de texto.

Tecnologías Utilizadas

Python 3: Lenguaje principal.

CustomTkinter: Para la interfaz gráfica de usuario moderna.

yt-dlp: El motor principal para descargar y procesar el contenido de YouTube.

Threading (multihilo): Para ejecutar el proceso de descarga en segundo plano sin congelar la interfaz.

FFmpeg: (Prerrequisito) Requerido por yt-dlp para la conversión de audio a MP3.

Instalación y Uso

1. Prerrequisito: FFmpeg

yt-dlp requiere que FFmpeg esté instalado en tu sistema y accesible desde el PATH.

Puedes descargarlo desde ffmpeg.org.

(En Windows) La forma más fácil es descargar el release essential build, descomprimirlo, y añadir la carpeta bin a tus variables de entorno (PATH).

2. Clonar el Repositorio

git clone [https://github.com/tu-usuario/tu-repositorio.git](https://github.com/tu-usuario/tu-repositorio.git)
cd tu-repositorio


3. Crear un Entorno Virtual (Recomendado)

python -m venv venv
source venv/bin/activate  # En Linux/macOS
.\venv\Scripts\activate   # En Windows


4. Instalar Dependencias

pip install -r requirements.txt


(Si no tienes un requirements.txt, puedes instalarlas manualmente)

pip install customtkinter yt-dlp


5. Ejecutar la Aplicación

python descargador_yt.py
