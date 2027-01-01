"""Read a photographed page twice with the Tesseract program."""
import csv
import io
import subprocess

from PIL import Image, ImageChops, ImageFilter, ImageOps


def tesseract(image, psm):
    buf = io.BytesIO()
    image.save(buf, "PNG")
    out = subprocess.run(["tesseract", "stdin", "stdout", "-l", "eng", "--psm", str(psm), "--dpi", "150", "tsv"],
                         input=buf.getvalue(), capture_output=True, check=True,
                         env={"OMP_THREAD_LIMIT": "1", "PATH": "/usr/bin:/usr/local/bin:/opt/homebrew/bin"}).stdout
    lines = {}
    for r in csv.DictReader(io.StringIO(out.decode("utf-8")), delimiter="\t", quoting=csv.QUOTE_NONE):
        if r["level"] == "5" and r["text"].strip():
            lines.setdefault((int(r["block_num"]), int(r["par_num"]), int(r["line_num"])), []).append(
                {"text": r["text"], "conf": float(r["conf"]), "top": int(r["top"])})
    return sorted(lines.values(), key=lambda l: min(w["top"] for w in l))


def even_light(image):
    grey = ImageOps.grayscale(image)
    paper = grey.resize((grey.width // 10, grey.height // 10)).filter(ImageFilter.MaxFilter(5))
    paper = paper.filter(ImageFilter.GaussianBlur(4)).resize(grey.size)
    flat = ImageChops.subtract(grey, paper, scale=1.0, offset=245)
    return flat.resize((int(grey.width * 1.3), int(grey.height * 1.3)), Image.BICUBIC)


def looks(image):
    return [tesseract(even_light(image), 6), tesseract(ImageOps.grayscale(image), 4)]
