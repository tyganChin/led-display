
from PIL import Image, ImageDraw, ImageFont, ImageSequence
import os


# ==================================================
# COLORS
# ==================================================

COLORS = {
    "white": (255, 255, 255),
    "black": (0, 0, 0),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "cyan": (0, 255, 255),
    "magenta": (255, 0, 255),
    "orange": (255, 165, 0),
    "purple": (160, 32, 240),
    "gold": (255, 215, 0),
    "silver": (192, 192, 192),
    "bronze": (205, 127, 50),
    "light_red": (255, 107, 107),
    "eggshell": (243, 235, 221),
}


def get_color(color):
    if isinstance(color, str):
        return COLORS.get(color.lower(), (255, 255, 255))
    return color


# ==================================================
# FONT
# ==================================================

def load_font(font_path=None):
    if font_path:
        return ImageFont.load(font_path)

    return ImageFont.load("assets/fonts/font5x7.pil")


# ==================================================
# CHARACTER RENDERING
# ==================================================

def render_text_line(text, font, color, spacing=1):
    """
    Render a complete line using the actual character images.

    Character widths are measured AFTER trimming transparent pixels.
    Spacing follows the existing character-spacing behavior.
    """

    characters = []

    for char in text:

        bbox = font.getbbox(char)

        char_width = max(
            1,
            font.getlength(char).__ceil__()
        )

        char_height = max(
            1,
            bbox[3] - bbox[1]
        )

        char_image = Image.new(
            "RGBA",
            (char_width, char_height),
            (0, 0, 0, 0)
        )

        if char == " ":

            # Preserve compact space behavior.
            space_width = max(1, char_width // 4)

            char_image = Image.new(
                "RGBA",
                (space_width, char_height),
                (0, 0, 0, 0)
            )

        else:

            char_draw = ImageDraw.Draw(char_image)

            char_draw.text(
                (0, -bbox[1]),
                char,
                font=font,
                fill=(*color, 255)
            )

            # Trim transparent pixels horizontally.
            actual_bbox = char_image.getbbox()

            if actual_bbox:
                char_image = char_image.crop(
                    (
                        actual_bbox[0],
                        0,
                        actual_bbox[2],
                        char_image.height
                    )
                )

        characters.append(char_image)

    char_height = max(
        (char.height for char in characters),
        default=1
    )

    # Calculate actual combined width.
    total_width = sum(
        char.width for char in characters
    )

    for i, char in enumerate(text[:-1]):
        if char != " ":
            total_width += spacing

    text_image = Image.new(
        "RGBA",
        (max(1, total_width), char_height),
        (0, 0, 0, 0)
    )

    # Combine characters.
    current_x = 0

    for i, char_image in enumerate(characters):

        text_image.alpha_composite(
            char_image,
            (current_x, 0)
        )

        if i < len(characters) - 1:

            current_x += char_image.width

            if text[i] != " ":
                current_x += spacing

    return text_image


# ==================================================
# AUTOMATIC BOX WRAPPING
# ==================================================

def wrap_text(text, font, color, max_width, max_height,
              spacing=1, size=1):
    """
    Automatically fill a box with as much text as possible.

    Uses actual rendered pixel widths rather than font estimates.

    - Wraps at word boundaries.
    - Splits words when necessary.
    - Uses as many lines as the box height allows.
    - Accounts for font size and character spacing.
    - Adds ... when text cannot fit.
    """

    def measure(text):
        rendered = render_text_line(
            text,
            font,
            color,
            spacing
        )

        return rendered.width * size

    def line_height(text):
        rendered = render_text_line(
            text,
            font,
            color,
            spacing
        )

        return rendered.height * size

    # Build lines by adding words until the actual rendered
    # width would exceed the available width.
    lines = []

    for paragraph in str(text).split("\n"):

        words = paragraph.split()

        if not words:
            lines.append("")
            continue

        current_line = ""

        for word in words:

            candidate = (
                current_line + " " + word
                if current_line else word
            )

            if measure(candidate) <= max_width:
                current_line = candidate
                continue

            # Current line is full. Start another.
            if current_line:
                lines.append(current_line)
                current_line = ""

            # If the word itself fits, start a new line.
            if measure(word) <= max_width:
                current_line = word
                continue

            # Split words that are wider than the entire box.
            remaining = word

            while remaining:

                part = ""

                for char in remaining:

                    if measure(part + char) <= max_width:
                        part += char
                    else:
                        break

                # Ensure forward progress even if one character
                # is wider than the available box.
                if not part:
                    part = remaining[0]

                if len(part) == len(remaining):
                    current_line = part
                    break

                lines.append(part)
                remaining = remaining[len(part):]

        if current_line:
            lines.append(current_line)

    # Determine how many complete rendered lines fit vertically.
    visible_lines = []
    used_height = 0

    for line in lines:

        height = line_height(line)

        # Original line spacing behavior.
        additional_height = height + size

        if used_height + additional_height > max_height:
            break

        visible_lines.append(line)
        used_height += additional_height

    # Determine whether text was truncated.
    truncated = len(visible_lines) < len(lines)

    # Add ellipsis to the final visible line.
    if truncated and visible_lines:

        last_line = visible_lines[-1]

        while last_line and measure(last_line + "...") > max_width:
            last_line = last_line[:-1]

        visible_lines[-1] = last_line + "..."

    return visible_lines


# ==================================================
# TEXT RENDERING
# ==================================================

def draw_text(
    image,
    text,
    x=0,
    x_end=None,
    y=0,
    color="white",
    size=1,
    font_path=None,
    spacing=1,
    background=None,
    border=False,
    underline=False,
    box_width=None,
    box_height=None,
    vertical_align="top"
):
    """
    Draw pixelated text onto an image.

    size=1: Original font size
    size=2: Double size
    size=3: Triple size

    spacing: Horizontal spacing between characters.

    x: Starting position / left boundary.

    x_end: Optional right boundary.
           Centers text between x and x_end and clips it.

    box_width:
        Optional width of automatic text wrapping box.

    box_height:
        Optional height of automatic text wrapping box.

    vertical_align:
        Vertical alignment inside a box: "top" (default),
        "center", or "bottom". Applies when both box dimensions
        are provided.

    When both box dimensions are provided:
        - Text automatically wraps.
        - Actual rendered pixel widths determine wrapping.
        - Text uses as much available space as possible.
        - Lines are individually centered horizontally.
        - The complete text block can be aligned vertically.
        - One border surrounds the entire box.

    Without both box dimensions, original behavior is retained.
    """

    if size < 1:
        raise ValueError("Text size must be at least 1.")

    if x_end is not None and x_end <= x:
        raise ValueError("x_end must be greater than x.")

    if box_width is not None and box_width <= 0:
        raise ValueError("box_width must be greater than 0.")

    if box_height is not None and box_height <= 0:
        raise ValueError("box_height must be greater than 0.")

    if vertical_align not in ("top", "center", "bottom"):
        raise ValueError(
            "vertical_align must be 'top', 'center', or 'bottom'."
        )

    color = get_color(color)

    if background is not None:
        background = get_color(background)

    font = load_font(font_path)

    box_mode = (
        box_width is not None
        and box_height is not None
    )

    # Generate lines.
    if box_mode:

        lines = wrap_text(
            text,
            font,
            color,
            box_width,
            box_height,
            spacing=spacing,
            size=size
        )

    else:
        lines = str(text).split("\n")

    # Draw the entire background box once.
    if box_mode and background is not None:

        draw = ImageDraw.Draw(image)

        draw.rectangle(
            [
                x,
                y,
                x + box_width - 1,
                y + box_height - 1
            ],
            fill=background
        )

    # Calculate the full rendered text-block height so vertical
    # alignment applies to the block as a whole, not each line.
    total_text_height = 0

    for i, line in enumerate(lines):
        line_image = render_text_line(line, font, color, spacing)
        total_text_height += line_image.height * size

        if i < len(lines) - 1:
            total_text_height += size

    vertical_offset = 0

    if box_mode:
        if vertical_align == "center":
            vertical_offset = (box_height - total_text_height) // 2
        elif vertical_align == "bottom":
            vertical_offset = box_height - total_text_height

        # Avoid shifting text above the box if it exceeds its height.
        vertical_offset = max(0, vertical_offset)

    current_y = y + vertical_offset

    final_draw_x = x
    final_text_width = 0
    final_text_height = 0

    for line in lines:

        # Render using the same function used for measuring.
        text_image = render_text_line(
            line,
            font,
            color,
            spacing
        )

        # Scale using nearest-neighbor interpolation.
        if size > 1:

            text_image = text_image.resize(
                (
                    text_image.width * size,
                    text_image.height * size
                ),
                Image.Resampling.NEAREST
            )

        # Determine horizontal position.
        draw_x = x

        if box_mode:

            draw_x = (
                x + (box_width - text_image.width) // 2
            )

        elif x_end is not None:

            available_width = x_end - x

            draw_x = (
                x + (available_width - text_image.width) // 2
            )

        final_draw_x = draw_x
        final_text_width = text_image.width
        final_text_height = text_image.height

        # Background for original non-box behavior.
        if not box_mode and background is not None:

            draw = ImageDraw.Draw(image)

            if x_end is not None:

                draw.rectangle(
                    [
                        x,
                        current_y,
                        x_end - 1,
                        current_y + text_image.height - 1
                    ],
                    fill=background
                )

            else:

                draw.rectangle(
                    [
                        draw_x,
                        current_y,
                        draw_x + text_image.width - 1,
                        current_y + text_image.height - 1
                    ],
                    fill=background
                )

        # Determine clipping boundaries.
        if box_mode:

            clip_left = x
            clip_right = x + box_width

        elif x_end is not None:

            clip_left = x
            clip_right = x_end

        else:

            clip_left = draw_x
            clip_right = draw_x + text_image.width

        # Clip to the horizontal region.
        actual_left = max(clip_left, draw_x)
        actual_right = min(
            clip_right,
            draw_x + text_image.width
        )

        if actual_right > actual_left:

            crop = text_image.crop(
                (
                    actual_left - draw_x,
                    0,
                    actual_right - draw_x,
                    text_image.height
                )
            )

            image.paste(
                crop,
                (actual_left, current_y),
                crop
            )

        # Original border behavior for non-box overlays.
        if border and not box_mode:

            border_color = get_color(
                border if isinstance(border, str) else "white"
            )

            draw = ImageDraw.Draw(image)

            box_left = x if x_end is not None else draw_x

            box_right = (
                x_end - 1
                if x_end is not None
                else draw_x + text_image.width - 1
            )

            draw.rectangle(
                [
                    box_left,
                    current_y,
                    box_right,
                    current_y + text_image.height - 1
                ],
                outline=border_color,
                width=1
            )

        current_y += text_image.height + size

    # Draw ONE border around the complete box.
    if box_mode and border:

        border_color = get_color(
            border if isinstance(border, str) else "white"
        )

        draw = ImageDraw.Draw(image)

        draw.rectangle(
            [
                x,
                y,
                x + box_width - 1,
                y + box_height - 1
            ],
            outline=border_color,
            width=1
        )

    # Optional underline.
    if underline and lines:

        underline_color = get_color(
            underline if isinstance(underline, str) else "white"
        )

        draw = ImageDraw.Draw(image)

        line_left = final_draw_x
        line_right = final_draw_x + final_text_width - 1

        underline_y = current_y - size - 1

        draw.line(
            [
                (line_left, underline_y),
                (line_right, underline_y)
            ],
            fill=underline_color,
            width=1
        )

    return image


# ==================================================
# GIF PROCESSING
# ==================================================

def overlay_text_on_gif(
    input_path,
    output_path,
    overlays,
    font_path=None
):
    """
    Apply multiple text overlays to every frame of a GIF.

    Each overlay supports:
        text, x, x_end, y, color, size,
        spacing, background, border, underline,
        box_width, box_height

    Input and output paths can be identical.
    """

    with Image.open(input_path) as gif:

        frames = []
        durations = []
        loop = gif.info.get("loop", 0)

        for frame in ImageSequence.Iterator(gif):

            frame_image = frame.convert("RGBA").copy()

            # Apply every overlay to this frame.
            for overlay in overlays:

                draw_text(
                    image=frame_image,
                    text=str(overlay["text"]),
                    x=overlay.get("x", 0),
                    x_end=overlay.get("x_end"),
                    y=overlay.get("y", 0),
                    color=overlay.get("color", "white"),
                    size=overlay.get("size", 1),
                    font_path=overlay.get("font_path", font_path),
                    spacing=overlay.get("spacing", 1),
                    background=overlay.get("background"),
                    border=overlay.get("border", False),
                    underline=overlay.get("underline", False),
                    box_width=overlay.get("box_width"),
                    box_height=overlay.get("box_height"),
                    vertical_align=overlay.get("vertical_align", "top")
                )

            frames.append(frame_image)
            durations.append(frame.info.get("duration", 100))

        if not frames:
            raise ValueError("GIF contains no frames.")

        frames[0].save(
            output_path,
            save_all=True,
            append_images=frames[1:],
            duration=durations,
            loop=loop,
            disposal=2,
            optimize=False
        )

    print(f"Created: {output_path}")
    print(f"Frames: {len(frames)}")
    print(f"Overlays: {len(overlays)}")
