# Miniature Railway — The Alpine Valley

Recursos y código de un widget personal de Claude para iOS: un valle ferroviario alpino ficticio, en miniatura 3D, que vive y crece solo.

Todo es original. La escena se modela con código y se renderiza con Blender (Cycles) fuera del widget; el widget solo elige y superpone imágenes terminadas. No hay modelos, texturas ni marcas de terceros.

## Contenido

| Carpeta | Qué contiene |
|---|---|
| `scenes/<estación>-<día>/<luz>.jpg` | El valle terminado: 17 combinaciones de estación y edad × 14 luces, 1092 × 1144 px |
| `sprites/<línea>-<posición>-<tren>-<luz>.png` | Trenes recortados en cada posición de la vía, con su sombra y lo que los tapa |
| `sprites/life-0-<nombre>-<luz>.png` | Animales, personas, barcos y acontecimientos |
| `overlays/` | Lluvia, nieve, arcoíris, fuegos artificiales, luciérnagas, hojas, bruma |
| `routes/network.json` | La red ferroviaria: nodos, líneas, curvas, túneles, puentes, paradas y posiciones |
| `config/trains.json` | La colección de 15 trenes |
| `portraits/` | Retratos de los trenes para el álbum |
| `tools/` | Los programas que modelan, renderizan, recortan y ensamblan |
| `tests/` | Las pruebas del motor |
| `widget/` | El código del widget |
| `manifest.json` | Lista de recursos, tamaños y commits fijados |

La edad (`<día>`) es la del mundo: 0, 7, 15, 30, 60, 90, 120, 180, 270 y 365. Solo existen las combinaciones que el calendario puede alcanzar.

## Ramas y distribución

jsDelivr no sirve paquetes de GitHub de más de 50 MB, así que las imágenes van en ramas separadas (`scenes-winter`, `scenes-spring`, `scenes-year`, `sprites`), y el widget las pide siempre por **commit exacto**. Cambiar una rama no altera el widget instalado. `main` contiene código y documentación.

## Volver a generar

```
pip install bpy opencv-python-headless scipy OpenEXR pillow imagequant
cd tools
python prod.py          # las luces de cada estación y edad
python pics.py winter 0 # imágenes terminadas
python sprites.py       # trenes y vida sobre la vía
python cut.py png       # recortes
python fx.py            # meteorología
```

## Privacidad

No hay claves, datos personales, ubicación ni identificadores de ningún dispositivo.
