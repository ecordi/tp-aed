# Generador de PDF aleatorio (texto + imagen)

Este proyecto crea un PDF con:
- Texto aleatorio generado usando `pandas` (muestreo sobre un vocabulario).
- Imagen aleatoria generada con `Pillow`.
- Composición del PDF con `reportlab`.

## Requisitos
- Python 3.10+

## Instalación de dependencias
```
python -m pip install -r requirements.txt
```

> Si tu Windows usa el lanzador, también puedes usar: `py -m pip install -r requirements.txt`.

## Uso
Generar un PDF por defecto en `output/reporte_aleatorio.pdf`:
```
python generate_random_pdf.py
```

Elegir salida y semilla reproducible:
```
python generate_random_pdf.py -o output/mi_reporte.pdf --seed 42
```

## Notas
- El texto se arma muestreando palabras con `pandas.DataFrame.sample()`.
- La imagen contiene formas y un rótulo; se escala al ancho de página.
