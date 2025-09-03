import argparse
import os
from datetime import datetime
from io import BytesIO

import numpy as np
import pandas as pd
from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer


def build_random_text(min_words: int = 60, max_words: int = 120, seed: int | None = None) -> str:
    """
    Crea un párrafo aleatorio usando pandas para muestreo.
    """
    rng = np.random.default_rng(seed)
    # Un pequeño vocabulario; puedes ampliar esta lista si quieres
    vocab = [
        "análisis", "datos", "proceso", "modelo", "aprendizaje", "automático", "serie",
        "tiempo", "imagen", "texto", "pipeline", "algoritmo", "evaluación", "métricas",
        "rendimiento", "aleatorio", "simulación", "sintético", "visualización", "patrones",
        "herramientas", "biblioteca", "transformación", "limpieza", "características",
        "entrenamiento", "validación", "pruebas", "producción", "sistema",
    ]
    # Colocamos el vocabulario en un DataFrame para usar pandas.sample
    df = pd.DataFrame({"word": vocab})

    target_n = int(rng.integers(min_words, max_words + 1))
    words = []
    while len(words) < target_n:
        # sample con reemplazo para permitir repeticiones y alcanzar el tamaño deseado
        take = min(20, target_n - len(words))
        sample = df.sample(n=take, replace=True, random_state=int(rng.integers(0, 1_000_000)))
        words.extend(sample["word"].tolist())

    # Insertamos puntuación simple
    sentence = []
    for i, w in enumerate(words, start=1):
        sentence.append(w)
        if i % 12 == 0:
            sentence.append(".")
    text = " ".join(sentence).replace(" .", ".")

    # Capitalizar y cerrar con punto
    if text and not text.endswith("."):
        text += "."
    if text:
        text = text[0].upper() + text[1:]
    return text


def build_random_image(width: int = 900, height: int = 500, seed: int | None = None) -> BytesIO:
    """
    Genera una imagen aleatoria con formas y texto.
    Devuelve un buffer BytesIO listo para ser embebido en el PDF.
    """
    rng = np.random.default_rng(seed)

    # Fondo aleatorio
    bg_color = tuple(int(c) for c in rng.integers(200, 256, size=3))
    img = PILImage.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(img)

    # Dibujar algunas formas aleatorias
    for _ in range(8):
        x1, y1 = rng.integers(0, width), rng.integers(0, height)
        x2, y2 = rng.integers(0, width), rng.integers(0, height)
        color = tuple(int(c) for c in rng.integers(0, 255, size=3))
        shape_type = rng.integers(0, 3)
        # Normalizar coordenadas para cumplir con x0<=x1 y y0<=y1
        x0, x1n = (x1, x2) if x1 <= x2 else (x2, x1)
        y0, y1n = (y1, y2) if y1 <= y2 else (y2, y1)
        if shape_type == 0:
            draw.rectangle([x0, y0, x1n, y1n], outline=color, width=3)
        elif shape_type == 1:
            draw.ellipse([x0, y0, x1n, y1n], outline=color, width=3)
        else:
            draw.line([x1, y1, x2, y2], fill=color, width=3)

    # Texto superpuesto
    overlay = "Imagen aleatoria"
    try:
        # Intentar una fuente común; si falla, usa la por defecto
        font = ImageFont.truetype("arial.ttf", size=32)
    except Exception:
        font = ImageFont.load_default()

    text_color = (30, 30, 30)
    bbox = draw.textbbox((0, 0), overlay, font=font)  # (l, t, r, b)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([10, 10, 20 + tw, 20 + th], fill=(255, 255, 255, 180))
    draw.text((15, 15), overlay, fill=text_color, font=font)

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def make_pdf(output_path: str, seed: int | None = None) -> str:
    """
    Crea un PDF con un título, fecha, un párrafo de texto aleatorio (usando pandas)
    y una imagen aleatoria generada con Pillow.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="Reporte aleatorio",
        author="Script Python",
    )

    styles = getSampleStyleSheet()
    story = []

    # Título
    title = "Reporte aleatorio"
    story.append(Paragraph(title, styles["Title"]))
    story.append(Spacer(1, 0.4 * cm))

    # Fecha
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    story.append(Paragraph(f"Generado: {date_str}", styles["Normal"]))
    story.append(Spacer(1, 0.6 * cm))

    # Texto aleatorio
    text = build_random_text(seed=seed)
    story.append(Paragraph(text, styles["BodyText"]))
    story.append(Spacer(1, 0.8 * cm))

    # Imagen aleatoria (escalada al ancho de la página manteniendo aspecto)
    img_buffer = build_random_image(seed=seed)
    img_flowable = Image(img_buffer)

    # Calcular ancho disponible
    page_w, _ = A4
    available_w = page_w - doc.leftMargin - doc.rightMargin

    # Dimensionar manteniendo aspecto
    iw, ih = PILImage.open(BytesIO(img_buffer.getvalue())).size
    scale = min(available_w / iw, 1.0)
    img_flowable.drawWidth = iw * scale
    img_flowable.drawHeight = ih * scale

    story.append(img_flowable)

    doc.build(story)
    return output_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Genera un PDF con texto e imagen aleatorios usando pandas y Pillow.")
    parser.add_argument(
        "-o",
        "--output",
        default=os.path.join("output", "reporte_aleatorio.pdf"),
        help="Ruta de salida del PDF (por defecto: output/reporte_aleatorio.pdf)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Semilla aleatoria para reproducibilidad (opcional)",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    pdf_path = make_pdf(args.output, seed=args.seed)
    print(f"PDF generado en: {os.path.abspath(pdf_path)}")


if __name__ == "__main__":
    main()
