import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QDialog, 
                             QLineEdit, QFileDialog, QMessageBox, QFrame, QGroupBox)
from PyQt5.QtCore import QTimer, Qt, QSize
from PyQt5.QtGui import QPainter, QFont, QPixmap, QColor, QFontDatabase, QIcon
from PIL import Image


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


ESTILOS = """
QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
}

QGroupBox {
    border: 2px solid #45475a;
    border-radius: 10px;
    margin-top: 10px;
    padding-top: 10px;
    font-weight: bold;
    font-size: 13px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top center;
    padding: 0 10px;
    color: #89b4fa;
}

QPushButton {
    background-color: #313244;
    border: none;
    border-radius: 8px;
    padding: 10px 16px;
    color: #cdd6f4;
    font-weight: bold;
    min-width: 80px;
    min-height: 35px;
}

QPushButton:hover {
    background-color: #45475a;
}

QPushButton:pressed {
    background-color: #585b70;
}

QPushButton:disabled {
    background-color: #313244;
    color: #6c7086;
}

QPushButton#btn_iniciar {
    background-color: #40a02b;
    color: white;
}

QPushButton#btn_iniciar:hover {
    background-color: #4caf50;
}

QPushButton#btn_pausar {
    background-color: #df8e1d;
    color: white;
}

QPushButton#btn_pausar:hover {
    background-color: #ff9800;
}

QPushButton#btn_reiniciar {
    background-color: #d20f39;
    color: white;
}

QPushButton#btn_reiniciar:hover {
    background-color: #e91e63;
}

QPushButton#btn_cerrar {
    background-color: #d20f39;
    color: white;
}

QPushButton#btn_cerrar:hover {
    background-color: #e91e63;
}

QPushButton#btn_maximizar {
    background-color: #1e66f5;
    color: white;
}

QPushButton#btn_maximizar:hover {
    background-color: #2196f3;
}

QPushButton#btn_fondo {
    background-color: #179299;
    color: white;
}

QPushButton#btn_fondo:hover {
    background-color: #00bcd4;
}

QPushButton#btn_mas {
    background-color: #40a02b;
    color: white;
    min-width: 50px;
}

QPushButton#btn_mas:hover {
    background-color: #4caf50;
}

QPushButton#btn_menos {
    background-color: #d20f39;
    color: white;
    min-width: 50px;
}

QPushButton#btn_menos:hover {
    background-color: #e91e63;
}

QLineEdit {
    background-color: #313244;
    border: 2px solid #45475a;
    border-radius: 6px;
    padding: 8px;
    color: #cdd6f4;
    font-size: 14px;
}

QLineEdit:focus {
    border-color: #89b4fa;
}

QLabel {
    color: #cdd6f4;
}

QLabel#lbl_titulo {
    font-size: 18px;
    font-weight: bold;
    color: #89b4fa;
}

QLabel#lbl_equipo_local {
    color: #40a02b;
    font-weight: bold;
    font-size: 14px;
}

QLabel#lbl_equipo_visita {
    color: #1e66f5;
    font-weight: bold;
    font-size: 14px;
}

QDialog {
    background-color: #1e1e2e;
}
"""


class PizarraWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pizarra de Fútbol")
        self.setGeometry(100, 100, 800, 600)
        
        self.running = False
        self.start_time = 0.0
        self.elapsed_time = 0.0 
        self.match_half = 1
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"
        
        self.background_img = None
        
        try:
            path = resource_path("background.png")
            if os.path.exists(path):
                self.background_img = QPixmap(path)
        except:
            pass

        self.timer = QTimer()
        self.timer.timeout.connect(self.actualizar_tiempo)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w, h = self.width(), self.height()
        
        if self.background_img and not self.background_img.isNull():
            painter.drawPixmap(0, 0, w, h, self.background_img.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))
        else:
            painter.fillRect(0, 0, w, h, QColor("#006400"))
        
        scale = min(w/800, h/600)
        
        def ds_x(x): return int(x * scale + (w - 800 * scale) / 2)
        def ds_y(y): return int(y * scale + (h - 600 * scale) / 2)
        def ds_f(s): return max(10, int(s * scale))
        
        font_periodo = QFont("Arial", ds_f(30), QFont.Bold)
        font_marcador = QFont("Arial", ds_f(120), QFont.Bold)
        font_tiempo = QFont("Arial", ds_f(60), QFont.Bold)
        
        painter.setFont(font_periodo)
        painter.setPen(Qt.white)
        painter.drawText(ds_x(400), ds_y(220), self.tiempo_periodo_str)
        
        painter.setFont(font_marcador)
        painter.drawText(ds_x(285), ds_y(300), self.marcador_local_str)
        painter.drawText(ds_x(400), ds_y(300), "-")
        painter.drawText(ds_x(515), ds_y(300), self.marcador_visita_str)
        
        painter.setFont(font_tiempo)
        painter.drawText(ds_x(400), ds_y(430), self.tiempo_str)

    def set_tiempo_especifico(self, min, seg, per):
        self.match_half = per
        self.tiempo_periodo_str = "FIN" if per > 2 else f"{per}T"
        
        min_interno = min if per == 1 else min - 45
        self.elapsed_time = max(0, (min_interno * 60) + seg)
        self.tiempo_str = f"{min:02d}:{seg:02d}"
        
        self.update()

    def actualizar_tiempo(self):
        if self.running:
            import time
            diff = self.elapsed_time + (time.time() - self.start_time)
            mins = int(diff // 60)
            secs = int(diff % 60)
            
            disp_mins = mins + 45 if self.match_half == 2 else mins
            
            if mins >= 45:
                self.detener_automaticamente()
            else:
                self.tiempo_str = f"{disp_mins:02d}:{secs:02d}"
                self.update()

    def iniciar_tiempo(self):
        import time
        if not self.running:
            self.running = True
            self.start_time = time.time()
            self.timer.start(1000)

    def pausar_tiempo(self):
        import time
        if self.running:
            self.running = False
            self.elapsed_time += (time.time() - self.start_time)
            self.timer.stop()

    def detener_automaticamente(self):
        self.pausar_tiempo()
        self.tiempo_str = "45:00" if self.match_half == 1 else "90:00"
        self.update()

    def avanzar_periodo(self):
        if self.match_half == 1:
            self.match_half = 2
            self.tiempo_periodo_str = "2T"
            self.tiempo_str = "45:00"
            self.elapsed_time = 0.0
        else:
            self.tiempo_periodo_str = "FIN"
            self.tiempo_str = "90:00"
        self.update()

    def reiniciar_juego(self):
        self.pausar_tiempo()
        self.elapsed_time = 0.0
        self.match_half = 1
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"
        self.update()

    def maximizar_pizarra(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def actualizar_fondo_archivo(self, ruta):
        self.background_img = QPixmap(ruta)
        self.update()

    def sumar_gol_local(self):
        self.marcador_local_str = str(int(self.marcador_local_str) + 1)
        self.update()

    def restar_gol_local(self):
        val = max(0, int(self.marcador_local_str) - 1)
        self.marcador_local_str = str(val)
        self.update()

    def sumar_gol_visita(self):
        self.marcador_visita_str = str(int(self.marcador_visita_str) + 1)
        self.update()

    def restar_gol_visita(self):
        val = max(0, int(self.marcador_visita_str) - 1)
        self.marcador_visita_str = str(val)
        self.update()


class ControlPanelWindow(QWidget):
    def __init__(self, pizarra_widget):
        super().__init__()
        self.pizarra = pizarra_widget
        self.setWindowTitle("Control de Pizarra")
        self.setGeometry(50, 50, 420, 520)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        titulo = QLabel("⚽ Panel de Control")
        titulo.setObjectName("lbl_titulo")
        titulo.setAlignment(Qt.AlignCenter)
        layout.addWidget(titulo)
        
        grupo_visualizacion = QGroupBox("Visualización")
        vis_layout = QHBoxLayout()
        
        self.btn_maximizar = QPushButton("🖥 Full Screen")
        self.btn_maximizar.setObjectName("btn_maximizar")
        self.btn_maximizar.clicked.connect(self.pizarra.maximizar_pizarra)
        
        self.btn_cerrar = QPushButton("✖ Cerrar")
        self.btn_cerrar.setObjectName("btn_cerrar")
        self.btn_cerrar.clicked.connect(self.cerrar_pizarra)
        
        vis_layout.addWidget(self.btn_maximizar)
        vis_layout.addWidget(self.btn_cerrar)
        grupo_visualizacion.setLayout(vis_layout)
        layout.addWidget(grupo_visualizacion)
        
        grupo_tiempo = QGroupBox("Cronómetro")
        tiempo_layout = QHBoxLayout()
        tiempo_layout.setSpacing(10)
        
        self.btn_iniciar = QPushButton("▶ Iniciar")
        self.btn_iniciar.setObjectName("btn_iniciar")
        self.btn_iniciar.clicked.connect(self.pizarra.iniciar_tiempo)
        
        self.btn_pausar = QPushButton("⏸ Pausar")
        self.btn_pausar.setObjectName("btn_pausar")
        self.btn_pausar.clicked.connect(self.pausar_tiempo)
        self.btn_pausar.setEnabled(False)
        
        tiempo_layout.addWidget(self.btn_iniciar)
        tiempo_layout.addWidget(self.btn_pausar)
        grupo_tiempo.setLayout(tiempo_layout)
        layout.addWidget(grupo_tiempo)
        
        grupo_ajustes = QGroupBox("Ajustes")
        ajustes_layout = QHBoxLayout()
        ajustes_layout.setSpacing(10)
        
        self.btn_ajustar_manual = QPushButton("⏱ Ajustar Tiempo")
        self.btn_ajustar_manual.clicked.connect(self.abrir_dialogo_tiempo)
        
        self.btn_siguiente_periodo = QPushButton("⏭ Sig. Periodo")
        self.btn_siguiente_periodo.clicked.connect(self.pizarra.avanzar_periodo)
        self.btn_siguiente_periodo.setEnabled(False)
        
        ajustes_layout.addWidget(self.btn_ajustar_manual)
        ajustes_layout.addWidget(self.btn_siguiente_periodo)
        grupo_ajustes.setLayout(ajustes_layout)
        layout.addWidget(grupo_ajustes)
        
        grupo_marcador = QGroupBox("Marcador")
        marcador_layout = QVBoxLayout()
        marcador_layout.setSpacing(10)
        
        fila_local = QHBoxLayout()
        lbl_local = QLabel("🏠 Local")
        lbl_local.setObjectName("lbl_equipo_local")
        
        btn_local_mas = QPushButton("+1")
        btn_local_mas.setObjectName("btn_mas")
        btn_local_mas.clicked.connect(self.pizarra.sumar_gol_local)
        
        btn_local_menos = QPushButton("-1")
        btn_local_menos.setObjectName("btn_menos")
        btn_local_menos.clicked.connect(self.pizarra.restar_gol_local)
        
        fila_local.addWidget(lbl_local)
        fila_local.addStretch()
        fila_local.addWidget(btn_local_menos)
        fila_local.addWidget(btn_local_mas)
        marcador_layout.addLayout(fila_local)
        
        fila_visita = QHBoxLayout()
        lbl_visita = QLabel("✈ Visita")
        lbl_visita.setObjectName("lbl_equipo_visita")
        
        btn_visita_mas = QPushButton("+1")
        btn_visita_mas.setObjectName("btn_mas")
        btn_visita_mas.clicked.connect(self.pizarra.sumar_gol_visita)
        
        btn_visita_menos = QPushButton("-1")
        btn_visita_menos.setObjectName("btn_menos")
        btn_visita_menos.clicked.connect(self.pizarra.restar_gol_visita)
        
        fila_visita.addWidget(lbl_visita)
        fila_visita.addStretch()
        fila_visita.addWidget(btn_visita_menos)
        fila_visita.addWidget(btn_visita_mas)
        marcador_layout.addLayout(fila_visita)
        
        grupo_marcador.setLayout(marcador_layout)
        layout.addWidget(grupo_marcador)
        
        btn_reiniciar = QPushButton("🔄 Reiniciar Juego")
        btn_reiniciar.setObjectName("btn_reiniciar")
        btn_reiniciar.clicked.connect(self.pizarra.reiniciar_juego)
        layout.addWidget(btn_reiniciar)
        
        btn_cambiar_fondo = QPushButton("🖼 Cambiar Fondo")
        btn_cambiar_fondo.setObjectName("btn_fondo")
        btn_cambiar_fondo.clicked.connect(self.cambiar_fondo)
        layout.addWidget(btn_cambiar_fondo)
        
        layout.addStretch()
        
        self.setLayout(layout)

    def pausar_tiempo(self):
        self.pizarra.pausar_tiempo()
        self.btn_iniciar.setEnabled(True)
        self.btn_pausar.setEnabled(False)
        self.btn_siguiente_periodo.setEnabled(True)

    def iniciar_tiempo_ui(self):
        self.btn_iniciar.setEnabled(False)
        self.btn_pausar.setEnabled(True)

    def abrir_dialogo_tiempo(self):
        dialogo = QDialog(self)
        dialogo.setWindowTitle("Ajustar Cronómetro")
        dialogo.setFixedSize(280, 260)
        dialogo.setWindowFlags(dialogo.windowFlags() | Qt.WindowStaysOnTopHint)
        
        layout = QVBoxLayout()
        layout.setSpacing(12)
        
        layout.addWidget(QLabel("Minuto:"))
        ent_min = QLineEdit()
        ent_min.setText("0")
        ent_min.setAlignment(Qt.AlignCenter)
        layout.addWidget(ent_min)
        
        layout.addWidget(QLabel("Segundo:"))
        ent_seg = QLineEdit()
        ent_seg.setText("00")
        ent_seg.setAlignment(Qt.AlignCenter)
        layout.addWidget(ent_seg)
        
        layout.addWidget(QLabel("Periodo (1 o 2):"))
        ent_per = QLineEdit()
        ent_per.setText(str(self.pizarra.match_half))
        ent_per.setAlignment(Qt.AlignCenter)
        layout.addWidget(ent_per)
        
        btn_aplicar = QPushButton("✓ Aplicar Cambios")
        btn_aplicar.setObjectName("btn_iniciar")
        
        def aplicar():
            try:
                m = int(ent_min.text())
                s = int(ent_seg.text())
                p = int(ent_per.text())
                self.pizarra.pausar_tiempo()
                self.pizarra.set_tiempo_especifico(m, s, p)
                dialogo.accept()
            except ValueError:
                QMessageBox.critical(dialogo, "Error", "Ingresa solo números válidos")
        
        btn_aplicar.clicked.connect(aplicar)
        layout.addWidget(btn_aplicar)
        
        dialogo.setLayout(layout)
        dialogo.exec_()

    def cambiar_fondo(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Seleccionar fondo", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)")
        if ruta:
            self.pizarra.actualizar_fondo_archivo(ruta)

    def cerrar_pizarra(self):
        self.pizarra.close()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(ESTILOS)
    
    pizarra = PizarraWidget()
    control = ControlPanelWindow(pizarra)
    
    control.btn_iniciar.clicked.connect(control.iniciar_tiempo_ui)
    control.btn_pausar.clicked.connect(control.pausar_tiempo)
    
    pizarra.show()
    control.show()
    
    control.destroyed.connect(lambda: pizarra.close())
    
    sys.exit(app.exec_())
