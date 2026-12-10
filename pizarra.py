import sys
import os
import time
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QDialog, QLineEdit,
                             QFileDialog, QMessageBox, QGroupBox)
from PyQt5.QtCore import QTimer, Qt, QRect, pyqtSignal
from PyQt5.QtGui import QPainter, QFont, QPixmap, QColor, QRegion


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
    font-family: Arial;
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
    cronometro_cambiado = pyqtSignal(bool)
    periodo_cambiado = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pizarra de Fútbol")
        self.setGeometry(100, 100, 800, 600)

        self._cerrando = False
        self.control_window = None
        self.running = False
        self.start_time = 0.0
        self.elapsed_time = 0.0 
        self.match_half = 1
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"
        
        self.background_img = None
        self.logo_local_img = None
        self.logo_visita_img = None

        try:
            path = resource_path("background.png")
            if os.path.exists(path):
                self.background_img = QPixmap(path)
        except Exception:
            pass

        self.timer = QTimer()
        self.timer.timeout.connect(self.actualizar_tiempo)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()

        # Color de respaldo por si no hay imagen de fondo o es transparente.
        painter.fillRect(0, 0, w, h, QColor("#006400"))

        if self.background_img and not self.background_img.isNull():
            painter.drawPixmap(0, 0, w, h, self.background_img.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))

        scale = min(w/800, h/600)

        def ds_y(y): return int(y * scale + (h - 600 * scale) / 2)
        def ds_f(s): return max(10, int(s * scale))

        def dibujar_logo(pixmap, lado, centro_x, centro_y):
            if pixmap is None or pixmap.isNull():
                return
            escalado = pixmap.scaled(int(lado), int(lado), Qt.KeepAspectRatio,
                                     Qt.SmoothTransformation)
            painter.drawPixmap(int(centro_x) - escalado.width() // 2,
                               int(centro_y) - escalado.height() // 2,
                               escalado)

        # Los logos ocupan un porcentaje del alto de la pantalla y se
        # mantienen pegados a los costados al cambiar de resolución.
        lado_logo = min(int(h * 0.38), int(w * 0.26))
        centro_y_logo = int(h * 0.46)
        margen = max(8, int(w * 0.015))

        # Se dibujan encima del fondo y debajo del marcador.
        dibujar_logo(self.logo_local_img, lado_logo,
                     margen + lado_logo / 2, centro_y_logo)
        dibujar_logo(self.logo_visita_img, lado_logo,
                     w - margen - lado_logo / 2, centro_y_logo)

        def dibujar_centrado(texto, arriba, alto, fuente):
            rect = QRect(int((w - 800 * scale) / 2), ds_y(arriba),
                         int(800 * scale), int(alto * scale))
            painter.setFont(fuente)
            painter.setPen(Qt.white)
            painter.drawText(rect, Qt.AlignCenter, texto)

        dibujar_centrado(self.tiempo_periodo_str, 125, 60,
                         QFont("Arial", ds_f(30), QFont.Bold))
        dibujar_centrado(f"{self.marcador_local_str} - {self.marcador_visita_str}",
                         180, 170, QFont("Arial", ds_f(120), QFont.Bold))
        dibujar_centrado(self.tiempo_str, 370, 90,
                         QFont("Arial", ds_f(60), QFont.Bold))

    def set_tiempo_especifico(self, minuto, segundo, periodo):
        if periodo not in (1, 2):
            raise ValueError("El periodo debe ser 1 o 2")
        if not 0 <= segundo <= 59:
            raise ValueError("Los segundos deben estar entre 0 y 59")
        if periodo == 1 and not 0 <= minuto <= 45:
            raise ValueError("En el 1er tiempo el minuto debe estar entre 0 y 45")
        if periodo == 2 and not 45 <= minuto <= 90:
            raise ValueError("En el 2do tiempo el minuto debe estar entre 45 y 90")

        self.match_half = periodo
        self.tiempo_periodo_str = f"{periodo}T"

        min_interno = minuto if periodo == 1 else minuto - 45
        self.elapsed_time = (min_interno * 60) + segundo
        self.tiempo_str = f"{minuto:02d}:{segundo:02d}"

        self.periodo_cambiado.emit(periodo)
        self.update()

    def actualizar_tiempo(self):
        if not self.running:
            return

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
        if self.match_half > 2 or self.running:
            return
        self.running = True
        self.start_time = time.time()
        self.timer.start(1000)
        self.cronometro_cambiado.emit(True)

    def pausar_tiempo(self):
        if self.running:
            self.running = False
            self.elapsed_time += (time.time() - self.start_time)
            self.timer.stop()
        self.cronometro_cambiado.emit(False)

    def detener_automaticamente(self):
        self.pausar_tiempo()
        self.tiempo_str = "45:00" if self.match_half == 1 else "90:00"
        self.update()

    def avanzar_periodo(self):
        if self.match_half >= 3:
            return

        self.pausar_tiempo()
        if self.match_half == 1:
            self.match_half = 2
            self.tiempo_periodo_str = "2T"
            self.tiempo_str = "45:00"
            self.elapsed_time = 0.0
        else:
            self.match_half = 3
            self.tiempo_periodo_str = "FIN"
            self.tiempo_str = "90:00"
            self.elapsed_time = 45 * 60

        self.periodo_cambiado.emit(self.match_half)
        self.update()

    def reiniciar_juego(self):
        self.pausar_tiempo()
        self.elapsed_time = 0.0
        self.match_half = 1
        self.tiempo_str = "00:00"
        self.marcador_local_str = "0"
        self.marcador_visita_str = "0"
        self.tiempo_periodo_str = "1T"
        self.periodo_cambiado.emit(1)
        self.update()

    def closeEvent(self, event):
        if not self._cerrando:
            self._cerrando = True
            if self.control_window is not None:
                self.control_window.close()
        super().closeEvent(event)

    def maximizar_pizarra(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def actualizar_fondo_archivo(self, ruta):
        self.background_img = QPixmap(ruta)
        self.update()

    @staticmethod
    def _recortar_transparencia(pixmap):
        """Quita los márgenes transparentes para que el logo llene su espacio."""
        mascara = pixmap.mask()
        if mascara.isNull():
            return pixmap
        rect = QRegion(mascara).boundingRect()
        if rect.isValid() and rect.width() > 0 and rect.height() > 0:
            return pixmap.copy(rect)
        return pixmap

    def cargar_logo_local(self, ruta):
        pixmap = QPixmap(ruta)
        if pixmap.isNull():
            return False
        self.logo_local_img = self._recortar_transparencia(pixmap)
        self.update()
        return True

    def cargar_logo_visita(self, ruta):
        pixmap = QPixmap(ruta)
        if pixmap.isNull():
            return False
        self.logo_visita_img = self._recortar_transparencia(pixmap)
        self.update()
        return True

    def quitar_logos(self):
        self.logo_local_img = None
        self.logo_visita_img = None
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
        self._cerrando = False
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
        self.btn_pausar.clicked.connect(self.pizarra.pausar_tiempo)
        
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

        grupo_logos = QGroupBox("Logos de equipos")
        logos_layout = QHBoxLayout()
        logos_layout.setSpacing(10)

        btn_logo_local = QPushButton("Logo Local")
        btn_logo_local.setObjectName("btn_fondo")
        btn_logo_local.clicked.connect(self.cargar_logo_local)

        btn_logo_visita = QPushButton("Logo Visita")
        btn_logo_visita.setObjectName("btn_fondo")
        btn_logo_visita.clicked.connect(self.cargar_logo_visita)

        btn_quitar_logos = QPushButton("Quitar")
        btn_quitar_logos.clicked.connect(self.pizarra.quitar_logos)

        logos_layout.addWidget(btn_logo_local)
        logos_layout.addWidget(btn_logo_visita)
        logos_layout.addWidget(btn_quitar_logos)
        grupo_logos.setLayout(logos_layout)
        layout.addWidget(grupo_logos)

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

        self.pizarra.cronometro_cambiado.connect(self.actualizar_estado_botones)
        self.pizarra.periodo_cambiado.connect(self.actualizar_estado_botones)
        self.actualizar_estado_botones()

    def actualizar_estado_botones(self, *_):
        en_marcha = self.pizarra.running
        finalizado = self.pizarra.match_half >= 3
        self.btn_iniciar.setEnabled(not en_marcha and not finalizado)
        self.btn_pausar.setEnabled(en_marcha)
        self.btn_siguiente_periodo.setEnabled(not en_marcha and not finalizado)

    def closeEvent(self, event):
        if not self._cerrando:
            self._cerrando = True
            self.pizarra.close()
        super().closeEvent(event)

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
            except ValueError:
                QMessageBox.critical(dialogo, "Error", "Ingresa solo números válidos")
                return

            try:
                self.pizarra.pausar_tiempo()
                self.pizarra.set_tiempo_especifico(m, s, p)
            except ValueError as exc:
                QMessageBox.critical(dialogo, "Error", str(exc))
                return

            dialogo.accept()
        
        btn_aplicar.clicked.connect(aplicar)
        layout.addWidget(btn_aplicar)
        
        dialogo.setLayout(layout)
        dialogo.exec_()

    def cambiar_fondo(self):
        ruta, _ = QFileDialog.getOpenFileName(self, "Seleccionar fondo", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)")
        if ruta:
            self.pizarra.actualizar_fondo_archivo(ruta)

    def _seleccionar_logo(self, titulo, cargador):
        ruta, _ = QFileDialog.getOpenFileName(
            self, titulo, "",
            "Imágenes (*.png *.webp *.svg *.jpg *.jpeg *.bmp)")
        if ruta and not cargador(ruta):
            QMessageBox.warning(self, "Logo inválido",
                                "No se pudo cargar la imagen seleccionada.")

    def cargar_logo_local(self):
        self._seleccionar_logo("Seleccionar logo del equipo local",
                               self.pizarra.cargar_logo_local)

    def cargar_logo_visita(self):
        self._seleccionar_logo("Seleccionar logo del equipo visitante",
                               self.pizarra.cargar_logo_visita)

    def cerrar_pizarra(self):
        self.close()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(ESTILOS)

    pizarra = PizarraWidget()
    control = ControlPanelWindow(pizarra)
    pizarra.control_window = control

    pizarra.show()
    control.show()

    sys.exit(app.exec_())
