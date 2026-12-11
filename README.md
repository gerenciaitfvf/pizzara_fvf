# Pizarra de Fútbol FVF

Aplicación de pizarra electrónica para partidos de fútbol, desarrollada en Python con PyQt5.

## Características

- **Control de tiempo**: Cronómetro con botones de iniciar, pausar y avanzar periodo
- **Categorías**: Sub 15 (35 min por tiempo), Sub 16 (40 min) y demás categorías (45 min)
- **Marcador**: Control de goles para equipo local y visita
- **Periodos**: Soporte para 1er tiempo, 2do tiempo y final
- **Pantalla completa**: Modo fullscreen para proyección
- **Fondo personalizable**: Cambiar imagen de fondo de la pizarra
- **Logos de equipos**: Cargar escudos PNG/WebP/SVG con transparencia y superponerlos al fondo
- **Ajuste manual**: Configurar tiempo y periodo exacto

## Requisitos

- Python 3.9 o superior
- PyQt5

## Instalación

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución

### Lanzador rápido (macOS / Linux)

```bash
./run.sh
```

El lanzador crea el entorno virtual e instala las dependencias la primera vez.

### Manual

Con el entorno virtual activado:

```bash
python pizarra.py
```

También se puede ejecutar directamente sin activarlo:

```bash
# macOS / Linux
.venv/bin/python pizarra.py

# Windows
.venv\Scripts\python pizarra.py
```

## Uso

1. Ejecutar el script `pizarra.py`
2. Se abrirán dos ventanas:
   - **Pizarra**: Muestra el marcador, tiempo y periodo (para proyectar)
   - **Control**: Panel de control para modificar el partido

### Controles

- **Categoría del partido**: Elige Sub 15 (35 min), Sub 16 (40 min) u Otras categorías (45 min)
- **Iniciar/Pausar**: Controla el cronómetro
- **Sig. Periodo**: Avanza al siguiente tiempo (1T → 2T → FIN)
- **+1 / -1**: Incrementa o decrementa goles
- **Ajustar Tiempo**: Configurar tiempo exacto manualmente. En el 2do tiempo se usa el minuto global del partido (45 a 90)
- **Cambiar Fondo**: Seleccionar imagen de fondo
- **Logo Local / Logo Visita**: Cargar el escudo de cada equipo. Se recomienda PNG con fondo transparente. Los logos se recortan automáticamente y se adaptan al tamaño de la pantalla
- **Quitar**: Elimina ambos logos
- **Reiniciar Juego**: Resetea marcador y tiempo (mantiene los logos)

El cronómetro se detiene automáticamente al terminar cada tiempo según la categoría seleccionada (35, 40 o 45 minutos).

## Compilar ejecutable (Windows)

```bash
pip install pyinstaller
pyinstaller --onefile --noconfirm --windowed --add-data "background.png;." pizarra.py
```
