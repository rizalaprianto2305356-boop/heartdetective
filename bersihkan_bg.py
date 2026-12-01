from pathlib import Path
from PIL import Image


def jpg_ke_png_transparan(jpg_path: Path):
    img = Image.open(jpg_path).convert("RGBA")
    width, height = img.size
    pixels = img.load()

    # Deteksi warna latar berdasarkan sudut kiri atas (0, 0)
    bg_r, bg_g, bg_b, _ = pixels[0, 0]
    is_black_bg = bg_r <= 25 and bg_g <= 25 and bg_b <= 25

    visited = set()
    stack = [(0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1)]

    while stack:
        x, y = stack.pop()
        if (x, y) in visited or not (0 <= x < width and 0 <= y < height):
            continue
        visited.add((x, y))

        r, g, b, _ = pixels[x, y]
        
        # Cek apakah piksel masih termasuk area background (hitam atau putih)
        if is_black_bg:
            is_bg = r <= 10 and g <= 10 and b <= 10
        else:
            is_bg = r >= 240 and g >= 240 and b >= 240

        if is_bg:
            pixels[x, y] = (0, 0, 0, 0)
            stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])

    # Auto-crop area transparan di pinggir
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    png_path = jpg_path.with_suffix(".png")
    img.save(png_path, "PNG")
    jpg_path.unlink()  # Hapus file .jpg lama
    print(f"✅ Siap dipakai: {png_path}")


if __name__ == "__main__":
    for jpg_file in Path("assets").rglob("*.jpg"):
        jpg_ke_png_transparan(jpg_file)