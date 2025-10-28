# --- Importación de Librerías ---
import customtkinter as ctk
import tkinter as tk # Para crear el menú contextual
from tkinter import filedialog, messagebox
import threading
import yt_dlp
import os

# --- Configuración de Apariencia ---
# Forzamos el modo oscuro para la paleta negro/gris
ctk.set_appearance_mode("dark")

# --- Definición de Colores Personalizados ---
COLOR_FONDO = "#2B2B2B"
COLOR_WIDGETS = "#343434"
COLOR_PRINCIPAL = "#7D3C98"
COLOR_HOVER = "#9B59B6"
COLOR_TEXTO = "#EAEAEA"


# --- Clase Principal de la Aplicación ---
# Hereda de ctk.CTk para crear nuestra ventana
class App(ctk.CTk):

    # Método constructor: Configura la ventana y crea los widgets
    def __init__(self):
        super().__init__()

        # --- Configuración de la Ventana Principal ---
        self.title("Descargador YouTube a MP3")
        self.geometry("700x550")
        self.minsize(700, 550)
        # Prevenimos el redimensionado (y maximizar)
        self.resizable(False, False)

        # --- Frame Principal ---
        self.main_frame = ctk.CTkFrame(self, fg_color=COLOR_FONDO)
        self.main_frame.pack(pady=30, padx=30, fill="both", expand=True)

        # --- Definición de los Widgets ---

        # Título
        self.title_label = ctk.CTkLabel(self.main_frame,
                                        text="Descargador YouTube a MP3",
                                        font=ctk.CTkFont(size=24, weight="bold"),
                                        text_color=COLOR_TEXTO)
        self.title_label.pack(pady=(10, 25))

        # Etiqueta para caja de texto
        self.links_label = ctk.CTkLabel(self.main_frame,
                                        text="Pega tus enlaces de YouTube (uno por línea):",
                                        text_color=COLOR_TEXTO)
        self.links_label.pack(pady=(10, 5), anchor="w", padx=20)

        # Caja de texto para enlaces
        self.links_textbox = ctk.CTkTextbox(self.main_frame, 
                                            height=150,
                                            fg_color=COLOR_WIDGETS,
                                            text_color=COLOR_TEXTO,
                                            border_color=COLOR_PRINCIPAL)
        self.links_textbox.pack(pady=10, padx=20, fill="x", expand=True)

        # --- INICIO: AÑADIR MENÚ CONTEXTUAL (CLIC DERECHO) ---
        self.create_right_click_menu()
        # Bind (asociar) el clic derecho a nuestra función
        # <Button-3> es clic derecho en Windows/Linux, <Button-2> es en macOS
        self.links_textbox.bind("<Button-3>", self.show_right_click_menu)
        self.links_textbox.bind("<Button-2>", self.show_right_click_menu)
        # --- FIN: AÑADIR MENÚ CONTEXTUAL ---

        # Etiqueta para ruta
        self.path_label = ctk.CTkLabel(self.main_frame, 
                                        text="Guardar en:",
                                        text_color=COLOR_TEXTO)
        self.path_label.pack(pady=(15, 5), anchor="w", padx=20)

        # Frame para la ruta y el botón
        self.path_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.path_frame.pack(fill="x", padx=20)

        # Campo de entrada para la ruta
        self.path_entry = ctk.CTkEntry(self.path_frame, 
                                        placeholder_text="Selecciona una carpeta...",
                                        fg_color=COLOR_WIDGETS,
                                        text_color=COLOR_TEXTO,
                                        border_color=COLOR_PRINCIPAL)
        self.path_entry.pack(side="left", fill="x", expand=True, ipady=4)

        # Botón para seleccionar carpeta
        self.path_button = ctk.CTkButton(self.path_frame,
                                         text="Seleccionar Carpeta",
                                         width=150,
                                         command=self.select_path,
                                         fg_color=COLOR_PRINCIPAL,
                                         hover_color=COLOR_HOVER)
        self.path_button.pack(side="right", padx=(12, 0))

        # Botón principal de Descarga
        self.download_button = ctk.CTkButton(self.main_frame,
                                             text="Descargar Canciones",
                                             font=ctk.CTkFont(size=14, weight="bold"),
                                             command=self.start_download_thread,
                                             fg_color=COLOR_PRINCIPAL,
                                             hover_color=COLOR_HOVER)
        self.download_button.pack(pady=25, padx=20, ipady=10, fill="x")

        # Etiqueta de Estado
        self.status_label = ctk.CTkLabel(self.main_frame, 
                                        text="", 
                                        font=ctk.CTkFont(size=12),
                                        text_color=COLOR_TEXTO)
        self.status_label.pack(pady=(5, 15))

    # --- INICIO: Métodos para el Menú Contextual ---

    def create_right_click_menu(self):
        """Crea el menú de clic derecho y lo personaliza con nuestros colores."""
        self.right_click_menu = tk.Menu(self, tearoff=0,
                                        bg=COLOR_WIDGETS, fg=COLOR_TEXTO,
                                        activebackground=COLOR_PRINCIPAL,
                                        activeforeground=COLOR_TEXTO,
                                        relief="flat")
        
        # Añadir comandos (usamos lambda para ejecutar la acción correcta)
        self.right_click_menu.add_command(label="Cortar",
                                          command=lambda: self.links_textbox.event_generate("<<Cut>>"))
        self.right_click_menu.add_command(label="Copiar",
                                          command=lambda: self.links_textbox.event_generate("<<Copy>>"))
        
        # Usamos un método personalizado para pegar
        self.right_click_menu.add_command(label="Pegar",
                                          command=self.paste_from_clipboard)
        
        self.right_click_menu.add_separator(background=COLOR_FONDO)
        self.right_click_menu.add_command(label="Seleccionar todo",
                                          command=self.select_all_textbox)

    def show_right_click_menu(self, event):
        """Muestra el menú en la posición del cursor."""
        try:
            self.right_click_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.right_click_menu.grab_release()

    def select_all_textbox(self):
        """Selecciona todo el texto en el CTkTextbox."""
        self.links_textbox.tag_add("sel", "1.0", "end-1c")
        self.links_textbox.focus_set() # Pone el foco de nuevo
        return "break" # Evita que otros bindings se ejecuten

    def paste_from_clipboard(self):
        """Obtiene el texto del portapapeles del sistema y lo pega."""
        try:
            clipboard_text = self.clipboard_get() 
            self.links_textbox.insert(tk.INSERT, clipboard_text) 
        except tk.TclError:
            pass # Ocurre si el portapapeles está vacío o no es texto

    # --- FIN: Métodos para el Menú Contextual ---

    # --- Métodos de la Clase ---

    # Abre el diálogo para seleccionar carpeta
    def select_path(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, folder_path)

    # Inicia la descarga en un hilo (thread) separado para no bloquear la GUI
    def start_download_thread(self):
        self.download_button.configure(state="disabled", text="Descargando...")
        download_thread = threading.Thread(target=self.download_links, daemon=True)
        download_thread.start()

    # Lógica principal de descarga (se ejecuta en el hilo secundario)
    def download_links(self):
        try:
            # 1. Obtener y limpiar URLs
            urls_raw = self.links_textbox.get("1.0", "end-1c")
            urls = [url.strip() for url in urls_raw.splitlines() if url.strip()]

            if not urls:
                self.show_error("¡No hay enlaces!", "Por favor, pega al menos un enlace de YouTube.")
                return

            # 2. Obtener ruta de guardado
            save_path = self.path_entry.get()
            if not save_path:
                self.show_error("¡Falta la ruta!", "Por favor, selecciona una carpeta para guardar los archivos.")
                return

            # 3. Asegurar que la carpeta exista
            os.makedirs(save_path, exist_ok=True)

            # 4. Configurar opciones de yt-dlp (MP3, 192kbps)
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(save_path, '%(title)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'ffmpeg_location': self.get_ffmpeg_path(),
                'ignoreerrors': True, # Continuar si un enlace falla
                'noplaylist': True, # --- ¡¡AQUÍ ESTÁ LA CORRECCIÓN!! ---
            }

            # 5. Iniciar la descarga iterando sobre las URLs
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                total_urls = len(urls)
                for i, url in enumerate(urls):
                    self.status_label.configure(text=f"Descargando {i+1} de {total_urls}...")
                    try:
                        ydl.download([url])
                    except Exception as e:
                        print(f"Error al descargar {url}: {e}") # Error en consola

            # 6. Finalizar
            self.status_label.configure(text=f"¡Descarga completada! {total_urls} enlaces procesados.")
            messagebox.showinfo("¡Éxito!", f"¡Descarga completada! Se procesaron {total_urls} enlaces.")

        except Exception as e:
            # Capturar error crítico
            self.show_error("Error Crítico", f"Ha ocurrido un error inesperado:\n{e}")
            self.status_label.configure(text="Error. Revisa la consola.")
        
        finally:
            # 7. Reactivar el botón (se ejecuta siempre)
            self.download_button.configure(state="normal", text="Descargar Canciones")

    # Método auxiliar para la ruta de ffmpeg
    def get_ffmpeg_path(self):
        # Devuelve None para que yt-dlp lo busque en el PATH del sistema
        return None 

    # Muestra un pop-up de error
    def show_error(self, title, message):
        messagebox.showerror(title, message)


# --- Punto de Entrada Principal (Ejecuta la app) ---
if __name__ == "__main__":
    app = App()
    app.mainloop()

