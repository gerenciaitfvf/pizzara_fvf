import tkinter as tk
from tkinter import filedialog, messagebox
from time import time
import os
import sys
from PIL import Image, ImageTk 

# =========================================================
# FUNCIÓN CLAVE PARA PYINSTALLER
# =========================================================
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# =========================================================
# CLASE 1: VENTANA DE CONTROL
# =========================================================
class ControlPanel:
    def __init__(self, master, app_ref):
        self.master = master
        self.app = app_ref
        
        master.title("Control de Pizarra")
        master.geometry("400x400")
        master.attributes('-topmost', True)
        
        self.frame_controles = tk.Frame(master, bg="lightgray")
        self.frame_controles.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- Fila 1: Visualización ---
        frame_visualizacion = tk.Frame(self.frame_controles, bg="lightgray")
        frame_visualizacion.pack(pady=5)

        self.btn_maximizar = tk.Button(frame_visualizacion, text="🖥️ Full Screen", command=self.app.maximizar_pizarra, font=("Arial", 10, "bold"), fg="blue")
        self.btn_maximizar.pack(side=tk.LEFT, padx=5)
        
        self.btn_cerrar = tk.Button(frame_visualizacion, text="❌ Cerrar", command=self.cerrar_pizarra, font=("Arial", 10, "bold"), fg="red")
        self.btn_cerrar.pack(side=tk.RIGHT, padx=5)
        
        # --- Fila 2: Tiempo y Periodo ---
        frame_tiempo = tk.Frame(self.frame_controles, bg="lightgray")
        frame_tiempo.pack(pady=5)
        
        self.btn_iniciar = tk.Button(frame_tiempo, text="▶️ Iniciar", command=self.app.iniciar_tiempo, font=("Arial", 10))
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)
        self.btn_pausar = tk.Button(frame_tiempo, text="⏸️ Pausar", command=self.app.pausar_tiempo, state=tk.DISABLED, font=("Arial", 10))
        self.btn_pausar.pack(side=tk.LEFT, padx=5)
        
        # --- Fila 3: Ajustes Extra ---
        frame_ajustes = tk.Frame(self.frame_controles, bg="lightgray")
        frame_ajustes.pack(pady=5)

        self.btn_ajustar_manual = tk.Button(frame_ajustes, text="⏱️ Ajustar Tiempo", command=self.abrir_dialogo_tiempo, font=("Arial", 10, "bold"), bg="#eee")
        self.btn_ajustar_manual.pack(side=tk.LEFT, padx=5)

        self.btn_siguiente_periodo = tk.Button(frame_ajustes, text="Sig. Periodo", command=self.app.avanzar_periodo, state=tk.DISABLED, font=("Arial", 10))
        self.btn_siguiente_periodo.pack(side=tk.LEFT, padx=5)
        
        # --- Fila 4: Marcador ---
        frame_marcador = tk.Frame(self.frame_controles, bg="lightgray")
        frame_marcador.pack(pady=10)
        
        tk.Label(frame_marcador, text="Local", bg="lightgray", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_marcador, text="+1", command=self.app.sumar_gol_local).pack(side=tk.LEFT)
        tk.Button(frame_marcador, text="-1", command=self.app.restar_gol_local).pack(side=tk.LEFT)
        
        tk.Label(frame_marcador, text=" | Visita", bg="lightgray", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
        tk.Button(frame_marcador, text="+1", command=self.app.sumar_gol_visita).pack(side=tk.LEFT)
        tk.Button(frame_marcador, text="-1", command=self.app.restar_gol_visita).pack(side=tk.LEFT)

        # --- Fila 5: Otros ---
        tk.Button(self.frame_controles, text="🔄 Reiniciar Juego", command=self.app.reiniciar_juego, bg="#ffcccc").pack(pady=5)
        tk.Button(self.frame_controles, text="🖼️ Cambiar Fondo", command=self.cambiar_fondo, bg="#ccffcc").pack(pady=5)

    def abrir_dialogo_tiempo(self):
        """Crea una ventana emergente para ajustar el tiempo exacto."""
        dialogo = tk.Toplevel(self.master)
        dialogo.title("Ajustar Cronómetro")
        dialogo.geometry("250x220")
        dialogo.attributes('-topmost', True)
        dialogo.resizable(False, False)

        tk.Label(dialogo, text="Minuto:").pack()
        ent_min = tk.Entry(dialogo, justify='center')
        ent_min.insert(0, "0")
        ent_min.pack()

        tk.Label(dialogo, text="Segundo:").pack()
        ent_seg = tk.Entry(dialogo, justify='center')
        ent_seg.insert(0, "00")
        ent_seg.pack()

        tk.Label(dialogo, text="Periodo (1 o 2):").pack()
        ent_per = tk.Entry(dialogo, justify='center')
        ent_per.insert(0, str(self.app.match_half))
        ent_per.pack()

        def aplicar():
            try:
                m, s, p = int(ent_min.get()), int(ent_seg.get()), int(ent_per.get())
                self.app.pausar_tiempo()
                self.app.set_tiempo_especifico(m, s, p)
                dialogo.destroy()
            except ValueError:
                messagebox.showerror("Error", "Ingresa solo números válidos")

        tk.Button(dialogo, text="Aplicar Cambios", command=aplicar, bg="green", fg="white").pack(pady=10)

    def cambiar_fondo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg;*.bmp")])
        if ruta: self.app.actualizar_fondo_archivo(ruta)

    def cerrar_pizarra(self):
        self.app.master.destroy()

# =========================================================
# CLASE 2: PIZARRA (LÓGICA Y VISUALIZACIÓN)
# =========================================================
class PizarraFutbol:
    def __init__(self, master):
        self.master = master
        self.master.title("Pizarra de Fútbol")
        self.master.geometry("800x600+100+100")
        
        # Variables de estado
        self.running = False
        self.start_time = 0.0
        self.elapsed_time = 0.0 
        self.match_half = 1
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"
        
        self.canvas = tk.Canvas(master, bg="#006400", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Carga de Imagen
        self.background_img_pil = None
        self.background_img_tk = None
        try:
            path = resource_path("background.png")
            if os.path.exists(path):
                self.background_img_pil = Image.open(path)
        except: pass

        self.master.bind("<Configure>", self.on_resize)
        self.draw_elements()

    def set_tiempo_especifico(self, min, seg, per):
        """Ajusta el tiempo exacto solicitado."""
        self.match_half = per
        self.tiempo_periodo_str = "FIN" if per > 2 else f"{per}T"
        
        # Si es 2T, internamente el reloj corre desde 0 pero muestra +45
        min_interno = min if per == 1 else min - 45
        self.elapsed_time = max(0, (min_interno * 60) + seg)
        self.tiempo_str = f"{min:02d}:{seg:02d}"
        
        self.canvas.delete("all")
        self.draw_elements()

    def on_resize(self, event):
        if event.widget == self.master:
            self.canvas.delete("all")
            self.draw_elements()
            
    def draw_elements(self):
        w, h = self.master.winfo_width(), self.master.winfo_height()
        scale = min(w/800, h/600)
        
        def ds_x(x): return int(x * scale + (w - 800 * scale) / 2)
        def ds_y(y): return int(y * scale + (h - 600 * scale) / 2)
        def ds_f(s): return max(10, int(s * scale))

        if self.background_img_pil:
            resized = self.background_img_pil.resize((w, h), Image.LANCZOS)
            self.background_img_tk = ImageTk.PhotoImage(resized)
            self.canvas.create_image(w/2, h/2, image=self.background_img_tk)

        self.id_periodo = self.canvas.create_text(ds_x(400), ds_y(220), text=self.tiempo_periodo_str, 
                                                 font=("Arial", ds_f(30), "bold"), fill="white")
        self.id_marcador_local = self.canvas.create_text(ds_x(285), ds_y(300), text=self.marcador_local_str, 
                                                         font=("Arial", ds_f(120), "bold"), fill="white")
        self.canvas.create_text(ds_x(400), ds_y(300), text="-", font=("Arial", ds_f(120), "bold"), fill="white")
        self.id_marcador_visita = self.canvas.create_text(ds_x(515), ds_y(300), text=self.marcador_visita_str, 
                                                          font=("Arial", ds_f(120), "bold"), fill="white")
        self.id_tiempo = self.canvas.create_text(ds_x(400), ds_y(430), text=self.tiempo_str, 
                                                 font=("Arial", ds_f(60), "bold"), fill="white")

    def actualizar_tiempo(self):
        if self.running:
            diff = self.elapsed_time + (time() - self.start_time)
            mins = int(diff // 60)
            secs = int(diff % 60)
            
            disp_mins = mins + 45 if self.match_half == 2 else mins
            
            if mins >= 45:
                self.detener_automaticamente()
            else:
                self.tiempo_str = f"{disp_mins:02d}:{secs:02d}"
                self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)
                self.timer = self.master.after(1000, self.actualizar_tiempo)

    def iniciar_tiempo(self):
        if not self.running:
            self.running = True
            self.start_time = time()
            self.actualizar_tiempo()
            app_control.btn_iniciar.config(state=tk.DISABLED)
            app_control.btn_pausar.config(state=tk.NORMAL)

    def pausar_tiempo(self):
        if self.running:
            self.running = False
            self.elapsed_time += (time() - self.start_time)
            try: self.master.after_cancel(self.timer)
            except: pass
            app_control.btn_iniciar.config(state=tk.NORMAL)
            app_control.btn_pausar.config(state=tk.DISABLED)
            app_control.btn_siguiente_periodo.config(state=tk.NORMAL)

    def detener_automaticamente(self):
        self.pausar_tiempo()
        self.tiempo_str = "45:00" if self.match_half == 1 else "90:00"
        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)

    def avanzar_periodo(self):
        if self.match_half == 1:
            self.match_half = 2
            self.tiempo_periodo_str, self.tiempo_str, self.elapsed_time = "2T", "45:00", 0.0
        else:
            self.tiempo_periodo_str, self.tiempo_str = "FIN", "90:00"
        self.canvas.itemconfig(self.id_periodo, text=self.tiempo_periodo_str)
        self.canvas.itemconfig(self.id_tiempo, text=self.tiempo_str)

    def reiniciar_juego(self):
        self.pausar_tiempo()
        self.elapsed_time, self.match_half = 0.0, 1
        self.tiempo_str, self.marcador_local_str, self.marcador_visita_str, self.tiempo_periodo_str = "00:00", "0", "0", "1T"
        self.canvas.delete("all")
        self.draw_elements()

    def maximizar_pizarra(self):
        state = not self.master.attributes('-fullscreen')
        self.master.attributes('-fullscreen', state)
        self.master.overrideredirect(state)
        app_control.btn_maximizar.config(text="🗗 Restaurar" if state else "🖥️ Full Screen")

    def actualizar_fondo_archivo(self, ruta):
        self.background_img_pil = Image.open(ruta)
        self.on_resize(None)

    def sumar_gol_local(self):
        self.marcador_local_str = str(int(self.marcador_local_str) + 1)
        self.canvas.itemconfig(self.id_marcador_local, text=self.marcador_local_str)

    def restar_gol_local(self):
        val = max(0, int(self.marcador_local_str) - 1)
        self.marcador_local_str = str(val)
        self.canvas.itemconfig(self.id_marcador_local, text=self.marcador_local_str)

    def sumar_gol_visita(self):
        self.marcador_visita_str = str(int(self.marcador_visita_str) + 1)
        self.canvas.itemconfig(self.id_marcador_visita, text=self.marcador_visita_str)

    def restar_gol_visita(self):
        val = max(0, int(self.marcador_visita_str) - 1)
        self.marcador_visita_str = str(val)
        self.canvas.itemconfig(self.id_marcador_visita, text=self.marcador_visita_str)

if __name__ == '__main__':
    root_pizarra = tk.Tk()
    app_pizarra = PizarraFutbol(root_pizarra)
    root_control = tk.Toplevel(root_pizarra) 
    app_control = ControlPanel(root_control, app_pizarra)
    root_control.protocol("WM_DELETE_WINDOW", lambda: root_pizarra.destroy())
    root_pizarra.mainloop()