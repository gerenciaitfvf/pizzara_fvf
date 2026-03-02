# Pizarra de Fútbol FVF

Aplicación de pizarra electrónica para partidos de fútbol, desarrollada en Python con PyQt5.

## Características

- **Control de tiempo**: Cronómetro con botones de iniciar, pausar y avanzar periodo
- **Marcador**: Control de goles para equipo local y visita
- **Periodos**: Soporte para 1er tiempo, 2do tiempo y final
- **Pantalla completa**: Modo fullscreen para proyección
- **Fondo personalizable**: Cambiar imagen de fondo de la pizarra
- **Ajuste manual**: Configurar tiempo y periodo exacto

## Requisitos

- Python 3.x
- PyQt5
- Pillow (PIL)

## Instalación

```bash
pip install PyQt5 Pillow
```

## Ejecución

```bash
python pizarra.py
```

## Uso

1. Ejecutar el script `pizarra.py`
2. Se abrirán dos ventanas:
   - **Pizarra**: Muestra el marcador, tiempo y periodo (para proyectar)
   - **Control**: Panel de control para modificar el partido

### Controles

- **Iniciar/Pausar**: Controla el cronómetro
- **Sig. Periodo**: Avanza al siguiente tiempo
- **+1 / -1**: Incrementa o decrementa goles
- **Ajustar Tiempo**: Configurar tiempo exacto manualmente
- **Cambiar Fondo**: Seleccionar imagen de fondo
- **Reiniciar Juego**: Resetea marcador y tiempo

## Compilar ejecutable (Windows)

```bash
pyinstaller --onefile --noconfirm --add-data "background.png;." pizarra.py
```
