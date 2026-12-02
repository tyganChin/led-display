
from pathlib import Path
from io import BytesIO
from rembg import remove, new_session
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from PIL import Image, ImageEnhance


# ==================================================
# CONFIGURATION
# ==================================================

PANEL_WIDTH = 64
PANEL_HEIGHT = 32
BACKGROUND = "black"

SCREENS_DIR = Path(__file__).parent / "../assets/images"


# ==================================================
# IMAGE LOADING
# ==================================================

def load_image(source, is_url=False):
    print(SCREENS_DIR)

    if is_url:
        request = Request(
            source,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urlopen(request, timeout=30) as response:
            image_data = response.read()

        return Image.open(BytesIO(image_data))

    input_path = Path(source)

    if not input_path.exists():
        raise FileNotFoundError(f"Image not found: {input_path}")

    return Image.open(input_path)


# ==================================================
# IMAGE PROCESSING
# ==================================================

def convert_image(
    source,
    is_url=False,
    name=None,
    x_offset=0,
    y_offset=0,
    width=PANEL_WIDTH,
    height=PANEL_HEIGHT,
    remove_background=False,
    transparent_color=None,
    color_tolerance=0,
    brightness=1.0
):
    SCREENS_DIR.mkdir(parents=True, exist_ok=True)

    if brightness < 0:
        raise ValueError("brightness must be >= 0.")

    # --------------------------------------------------
    # DETERMINE OUTPUT FILENAME
    # --------------------------------------------------

    if name:
        filename = name
    elif is_url:
        filename = Path(urlparse(source).path).stem or "downloaded_image"
    else:
        filename = Path(source).stem

    output_path = SCREENS_DIR / f"{filename}.gif"

    # --------------------------------------------------
    # LOAD IMAGE
    # --------------------------------------------------

    image = load_image(source, is_url).convert("RGBA")

    original_width, original_height = image.size
    aspect_ratio = width / height

    print(f"Original resolution: {original_width}x{original_height}")

    # --------------------------------------------------
    # REMOVE BACKGROUND
    # --------------------------------------------------

    if remove_background:
        rembg_session = new_session("u2netp")
        image = remove(image, session=rembg_session).convert("RGBA")

    # --------------------------------------------------
    # REPLACE SPECIFIC COLOR WITH TRANSPARENCY
    # --------------------------------------------------

    if transparent_color is not None:
        if len(transparent_color) != 3:
            raise ValueError("transparent_color must be an RGB tuple.")

        if not 0 <= color_tolerance <= 441.7:
            raise ValueError("color_tolerance must be between 0 and 441.7.")

        tr, tg, tb = transparent_color

        pixels = image.load()

        for y in range(image.height):
            for x in range(image.width):
                r, g, b, a = pixels[x, y]

                distance = (
                    (r - tr) ** 2 +
                    (g - tg) ** 2 +
                    (b - tb) ** 2
                ) ** 0.5

                if distance <= color_tolerance:
                    pixels[x, y] = (r, g, b, 0)

    # --------------------------------------------------
    # CENTER CROP WITH X/Y OFFSET
    # --------------------------------------------------

    original_width, original_height = image.size
    original_ratio = original_width / original_height

    if original_ratio > aspect_ratio:
        # Image is too wide
        new_width = int(original_height * aspect_ratio)

        left = (original_width - new_width) // 2 + x_offset
        left = max(0, min(left, original_width - new_width))

        image = image.crop((
            left,
            0,
            left + new_width,
            original_height
        ))

    elif original_ratio < aspect_ratio:
        # Image is too tall
        new_height = int(original_width / aspect_ratio)

        top = (original_height - new_height) // 2 + y_offset
        top = max(0, min(top, original_height - new_height))

        image = image.crop((
            0,
            top,
            original_width,
            top + new_height
        ))

    # --------------------------------------------------
    # RESIZE / PIXELATE
    # --------------------------------------------------

    image = image.resize(
        (width, height),
        Image.Resampling.LANCZOS
    )

    # --------------------------------------------------
    # ADJUST BRIGHTNESS
    # --------------------------------------------------

    if brightness != 1.0:
        alpha = image.getchannel("A")
        rgb = image.convert("RGB")

        rgb = ImageEnhance.Brightness(rgb).enhance(brightness)

        image = rgb.convert("RGBA")
        image.putalpha(alpha)

    # --------------------------------------------------
    # EXPORT GIF
    # --------------------------------------------------

    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")

    # Check whether the image contains transparency.
    has_transparency = alpha.getextrema()[0] < 255

    if has_transparency:
        # Convert RGB to a 255-color palette.
        paletted = rgba.convert("RGB").quantize(colors=255)
        palette = paletted.getpalette()

        # Reserve palette index 0 for transparency.
        output = Image.new("P", rgba.size)
        output.putpalette([0, 0, 0] + palette[:765])

        # Shift colors to indices 1-255.
        pixels = [p + 1 for p in paletted.getdata()]

        # Apply transparency.
        output.putdata([
            0 if a < 128 else p
            for p, a in zip(pixels, alpha.getdata())
        ])

        output.save(
            output_path,
            format="GIF",
            transparency=0,
            disposal=2,
            optimize=False
        )

    else:
        image.convert("RGB").save(
            output_path,
            format="GIF"
        )

    print(f"\nCreated: {output_path}")
    print(f"Resolution: {width}x{height}")
    print(f"Crop offset: X={x_offset}, Y={y_offset}")
    print(f"Brightness: {brightness}")

    if transparent_color is not None:
        print(f"Transparent color: {transparent_color}")
        print(f"Color tolerance: {color_tolerance}")

    return output_path
