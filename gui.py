import customtkinter as ctk
import threading
import os
from tkinter import messagebox, filedialog

from downloader import extract_info, prepare_filename_from_info, download as dl_download
from utils import fetch_thumbnail_image

try:
    from PIL import ImageTk
    PILTK_AVAILABLE = True
except Exception:
    PILTK_AVAILABLE = False

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AppDescargador(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Youtube Downloader")
        self.geometry("780x400")
        self.resizable(False, False)

        self.carpeta_destino = None
        self.current_output_path = None
        self._preview_image = None

        self._build_ui()

    def _build_ui(self):
        # --- Top: título ---
        top_frame = ctk.CTkFrame(self)
        top_frame.pack(fill='x', padx=12, pady=(12, 6))
        self.label_titulo = ctk.CTkLabel(top_frame, text="Youtube Downloader", font=("Arial", 24, "bold"))
        self.label_titulo.pack()

        # --- Input frame: URL, carpeta, formato, botones ---
        input_frame = ctk.CTkFrame(self)
        input_frame.pack(fill='x', padx=12, pady=6)

        # URL
        url_row = ctk.CTkFrame(input_frame)
        url_row.pack(fill='x', pady=(6, 4))
        self.label_url = ctk.CTkLabel(url_row, text="Enlace del video:")
        self.label_url.pack(anchor='w')
        self.entry_url = ctk.CTkEntry(url_row, placeholder_text="Pega aquí el enlace del video")
        self.entry_url.pack(fill='x', pady=4)

        # Carpeta y formato en una fila
        opts_row = ctk.CTkFrame(input_frame)
        opts_row.pack(fill='x', pady=(6, 4))
        left_opts = ctk.CTkFrame(opts_row)
        left_opts.pack(side='left', fill='x', expand=True)
        right_opts = ctk.CTkFrame(opts_row)
        right_opts.pack(side='right')

        # Carpeta
        self.label_carpeta = ctk.CTkLabel(left_opts, text="Carpeta de destino:")
        self.label_carpeta.pack(anchor='w')
        folder_row = ctk.CTkFrame(left_opts)
        folder_row.pack(fill='x', pady=4)
        self.label_ruta = ctk.CTkLabel(folder_row, text="(ninguna seleccionada)")
        self.label_ruta.pack(side='left', fill='x', expand=True)
        self.boton_carpeta = ctk.CTkButton(folder_row, text="Seleccionar carpeta", width=160, command=self.elegir_carpeta)
        self.boton_carpeta.pack(side='right', padx=(8, 0))

        # Formato y descargar
        self.opciones = ["MP4 (video)", "MP3 (audio)"]
        self.formato = ctk.CTkOptionMenu(right_opts, values=self.opciones, width=160)
        self.formato.pack(padx=6, pady=(18, 0))
        self.boton_descargar = ctk.CTkButton(right_opts, text="⬇️ Descargar", width=160, command=self.iniciar_descarga)
        self.boton_descargar.pack(padx=6, pady=(6, 0))

        # --- Info frame: miniatura y detalles ---
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(fill='x', padx=12, pady=8)

        # Preview (izquierda)
        preview_left = ctk.CTkFrame(info_frame, width=180)
        preview_left.pack(side='left', padx=(0, 10))
        self.preview_label = ctk.CTkLabel(preview_left, text="Preview no disponible", width=160, height=90)
        self.preview_label.pack(padx=8, pady=8)

        # Detalles (derecha)
        details = ctk.CTkFrame(info_frame)
        details.pack(side='left', fill='both', expand=True)
        self.label_nombre = ctk.CTkLabel(details, text="", font=("Arial", 16, "bold"))
        self.label_nombre.pack(anchor='w', pady=(4, 2))
        self.label_estado = ctk.CTkLabel(details, text="", anchor='w')
        self.label_estado.pack(anchor='w', pady=(0, 8))

        # Botón abrir preview a la derecha de detalles
        self.boton_preview = ctk.CTkButton(details, text="Abrir preview", width=140, command=self.abrir_preview)
        self.boton_preview.pack(anchor='e', pady=(6, 0))

        # Ruta al archivo que se está descargando (puede ser parcial)
        self.current_output_path = None

        # --- Progress frame (abajo) ---
        progress_frame = ctk.CTkFrame(self)
        progress_frame.pack(fill='x', padx=12, pady=(6, 12))
        self.progreso = ctk.CTkProgressBar(progress_frame)
        self.progreso.set(0)
        self.progreso.pack(fill='x', padx=6, pady=(6, 4))
        # Estado final (porcentaje limpio)
        self.label_estado.configure(text="Listo")

    def elegir_carpeta(self):
        carpeta = filedialog.askdirectory()
        if carpeta:
            self.carpeta_destino = carpeta
            self.label_ruta.configure(text=carpeta)

    def abrir_preview(self):
        """Abrir el archivo parcial en el reproductor por defecto (Windows: os.startfile)."""
        if self.current_output_path and os.path.exists(self.current_output_path):
            try:
                os.startfile(self.current_output_path)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el preview: {e}")
        else:
            messagebox.showinfo("Preview", "El archivo parcial aún no está disponible.")

    def iniciar_descarga(self):
        url = self.entry_url.get().strip()
        formato = self.formato.get()

        if not url:
            messagebox.showerror("Error", "Por favor, ingresa un enlace válido.")
            return
        if not self.carpeta_destino:
            messagebox.showerror("Error", "Selecciona una carpeta de destino.")
            return

        self.boton_descargar.configure(state="disabled")
        self.label_estado.configure(text="Descargando... ⏳")
        self.progreso.set(0)

        hilo = threading.Thread(target=self._descargar_video, args=(url, formato), daemon=True)
        hilo.start()

    def _descargar_video(self, url, formato):
        try:
            if formato.startswith("MP3"):
                opciones = {
                    'format': 'm4a/bestaudio/best',
                    'outtmpl': f'{self.carpeta_destino}/%(title)s.m4a',
                    'progress_hooks': [self._progress_hook],
                    'noplaylist': True,
                }
            else:
                opciones = {
                    'format': 'best[ext=mp4]/best',
                    'outtmpl': f'{self.carpeta_destino}/%(title)s.mp4',
                    'progress_hooks': [self._progress_hook],
                    'noplaylist': True,
                }

            info = extract_info(url, opciones)

            try:
                filename = prepare_filename_from_info(info, opciones)
                self.current_output_path = filename
            except Exception:
                self.current_output_path = None

            title = info.get('title') or ''
            if self.current_output_path:
                nombre_sin_ext = os.path.splitext(os.path.basename(self.current_output_path))[0]
            else:
                nombre_sin_ext = os.path.splitext(title)[0]
            self.after(0, lambda: self.label_nombre.configure(text=nombre_sin_ext))

            # miniatura
            thumb_img = fetch_thumbnail_image(info.get('thumbnail'))
            if thumb_img and PILTK_AVAILABLE:
                tk_img = ImageTk.PhotoImage(thumb_img)
                self._preview_image = tk_img
                self.after(0, lambda: self.preview_label.configure(image=tk_img, text=""))

            # Ejecutar la descarga
            dl_download(url, opciones, progress_hook=self._progress_hook)

            self.after(0, lambda: self.label_estado.configure(text="✅ Descarga completada."))
            messagebox.showinfo("Éxito", "Video descargado correctamente.")

        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error: {str(e)}")
        finally:
            self.after(0, lambda: self.boton_descargar.configure(state="normal"))
            self.after(0, lambda: self.progreso.set(0))

    def _progress_hook(self, d):
        status = d.get('status')
        if status == 'downloading':
            try:
                downloaded = d.get('downloaded_bytes', 0) or 0
                total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0

                if total and total > 0:
                    p = (downloaded / total) * 100
                else:
                    pct_str = d.get('_percent_str', '0%')
                    pct_clean = ''.join(c for c in pct_str if c.isdigit() or c == '.')
                    p = float(pct_clean) if pct_clean else 0.0

                p_entero = max(0, min(100, int(round(p))))
                self.after(0, lambda: self.progreso.set(p_entero / 100))
                self.after(0, lambda: self.label_estado.configure(text=f"Descargando... {p_entero}%"))
            except Exception:
                self.after(0, lambda: self.label_estado.configure(text="Descargando..."))
        elif status == 'finished':
            self.after(0, lambda: self.progreso.set(1))
            self.after(0, lambda: self.label_estado.configure(text="Descargando... 100%"))


if __name__ == "__main__":
    app = AppDescargador()
    app.mainloop()
