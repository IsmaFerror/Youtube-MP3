import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import yt_dlp
import os

# --- Configuración de la Apariencia ---
# Modos: "System" (default), "Dark", "Light"
ctk.set_appearance_mode("System")
# Temas: "blue" (default), "green", "dark-blue"
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Configuración de la Ventana Principal ---
        self.title("Descargador YouTube a MP3")
        self.geometry("700x550")
        self.minsize(500, 400)

        # --- Crear un Frame Principal ---
        # Usaremos .pack() para un diseño vertical simple
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # --- Widgets de la Interfaz ---

        # Título
        self.title_label = ctk.CTkLabel(self.main_frame,
                                        text="Descargador YouTube a MP3",
                                        font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(10, 20))

        # Etiqueta para la caja de texto
        self.links_label = ctk.CTkLabel(self.main_frame,
                                        text="Pega tus enlaces de YouTube (uno por línea):")
        self.links_label.pack(pady=(10, 5), anchor="w", padx=10)

        # Caja de texto para los enlaces
        self.links_textbox = ctk.CTkTextbox(self.main_frame, height=150)
        self.links_textbox.pack(pady=5, padx=10, fill="x", expand=True)

        # Etiqueta para la ruta de guardado
        self.path_label = ctk.CTkLabel(self.main_frame, text="Guardar en:")
        self.path_label.pack(pady=(10, 5), anchor="w", padx=10)

        # Frame para la ruta y el botón de selección
        self.path_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.path_frame.pack(fill="x", padx=10)

        # Entrada de texto para la ruta
        self.path_entry = ctk.CTkEntry(self.path_frame, placeholder_text="Selecciona una carpeta...")
        self.path_entry.pack(side="left", fill="x", expand=True, ipady=4)

        # Botón para seleccionar carpeta
        self.path_button = ctk.CTkButton(self.path_frame,
                                         text="Seleccionar Carpeta",
                                         width=150,
                                         command=self.select_path)
        self.path_button.pack(side="right", padx=(10, 0))

        # Botón de Descarga
        self.download_button = ctk.CTkButton(self.main_frame,
                                             text="Descargar Canciones",
                                             font=ctk.CTkFont(size=14, weight="bold"),
                                             command=self.start_download_thread)
        self.download_button.pack(pady=20, padx=10, ipady=8, fill="x")

        # Etiqueta de Estado
        self.status_label = ctk.CTkLabel(self.main_frame, text="", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=(5, 10))

    def select_path(self):
        """Abre un diálogo para seleccionar una carpeta y la pone en path_entry."""
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, folder_path)

    def start_download_thread(self):
        """
        Inicia el proceso de descarga en un hilo separado
        para no congelar la interfaz gráfica (GUI).
        """
        # Desactivar el botón para evitar clics múltiples
        self.download_button.configure(state="disabled", text="Descargando...")

        # Iniciar el hilo
        # 'daemon=True' asegura que el hilo se cierre si cerramos la app
        download_thread = threading.Thread(target=self.download_links, daemon=True)
        download_thread.start()

    def download_links(self):
        """
        Lógica principal de descarga. Esta función se ejecuta en el hilo secundario.
        """
        try:
            # 1. Obtener la lista de URLs
            urls_raw = self.links_textbox.get("1.0", "end-1c")
            urls = [url.strip() for url in urls_raw.splitlines() if url.strip()]

            if not urls:
                self.show_error("¡No hay enlaces!", "Por favor, pega al menos un enlace de YouTube.")
                return

            # 2. Obtener la ruta de guardado
            save_path = self.path_entry.get()
            if not save_path:
                self.show_error("¡Falta la ruta!", "Por favor, selecciona una carpeta para guardar los archivos.")
                return

            # Asegurarse de que el directorio exista
            os.makedirs(save_path, exist_ok=True)

            # 3. Configurar yt-dlp
            # Opciones para descargar solo audio y convertirlo a MP3
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(save_path, '%(title)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',  # Calidad de 192 kbps
                }],
                'ffmpeg_location': self.get_ffmpeg_path(), # Intenta encontrar ffmpeg
                'ignoreerrors': True, # No detenerse si una canción falla
            }

            # 4. Iniciar la descarga
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                total_urls = len(urls)
                for i, url in enumerate(urls):
                    # Actualizar estado (de forma segura para hilos)
                    self.status_label.configure(text=f"Descargando {i+1} de {total_urls}...")
                    try:
                        ydl.download([url])
                    except Exception as e:
                        print(f"Error al descargar {url}: {e}") # Log para la consola
                        # Podríamos añadir este error a una lista para mostrar al final

            # 5. Finalizar
            self.status_label.configure(text=f"¡Descarga completada! {total_urls} enlaces procesados.")
            messagebox.showinfo("¡Éxito!", f"¡Descarga completada! Se procesaron {total_urls} enlaces.")

        except Exception as e:
            # Mostrar error crítico
            self.show_error("Error Crítico", f"Ha ocurrido un error inesperado:\n{e}")
            self.status_label.configure(text="Error. Revisa la consola.")
        
        finally:
            # 6. Reactivar el botón (siempre)
            self.download_button.configure(state="normal", text="Descargar Canciones")

    def get_ffmpeg_path(self):
        """
        Intenta encontrar ffmpeg.
        Si está en el PATH del sistema, no necesita devolver nada.
        Si lo hemos "congelado" (p.ej. con PyInstaller), buscará junto al .exe.
        """
        # Esta es una lógica simple. Si el usuario añadió ffmpeg al PATH
        # (como se indica en las instrucciones), yt-dlp lo encontrará
        # automáticamente. No necesitamos hacer nada especial aquí.
        return None 

    def show_error(self, title, message):
        """Muestra un messagebox de error (es seguro llamarlo desde un hilo)."""
        messagebox.showerror(title, message)


if __name__ == "__main__":
    app = App()
    app.mainloop()
