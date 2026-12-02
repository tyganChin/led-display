from PIL import Image, ImageSequence
from math import lcm


def overlay_gifs(
    background_gif,
    overlays,
    output_gif,
    screen_size=(64, 32),
):
    """
    Overlay multiple animated GIFs or static images on an animated background.
    Preserves transparency in the output GIF.
    """

    def load_frames(path):
        image = Image.open(path)
        frames = []
        durations = []

        is_animated = getattr(image, "is_animated", False)

        if is_animated:
            for frame in ImageSequence.Iterator(image):
                frames.append(frame.convert("RGBA").copy())
                durations.append(
                    max(20, int(frame.info.get(
                        "duration", image.info.get("duration", 100)
                    )))
                )
        else:
            frames.append(image.convert("RGBA").copy())
            durations.append(100)

        if not frames:
            raise ValueError(f"No frames found in image: {path}")

        return frames, durations

    def cumulative(durations):
        result = [0]
        for duration in durations:
            result.append(result[-1] + duration)
        return result

    def frame_at(frames, cumulative_times, cycle_duration, timestamp):
        local_time = timestamp % cycle_duration

        for i in range(len(cumulative_times) - 1):
            if cumulative_times[i] <= local_time < cumulative_times[i + 1]:
                return frames[i]

        return frames[0]

    def convert_to_gif_frame(frame):
        """Convert an RGBA frame to a GIF-compatible frame with transparency."""

        rgba = frame.convert("RGBA")
        alpha = rgba.getchannel("A")

        # Quantize RGB to 255 colors, reserving palette index 0 for transparency.
        rgb = rgba.convert("RGB")
        quantized = rgb.quantize(colors=255)

        palette = quantized.getpalette()

        # Shift all palette indices up by one.
        shifted_palette = [0, 0, 0] + palette[:765]
        shifted_palette = shifted_palette[:768]
        shifted_palette += [0] * (768 - len(shifted_palette))

        pixels = quantized.load()
        alpha_pixels = alpha.load()

        output = Image.new("P", rgba.size)
        output.putpalette(shifted_palette)

        output_pixels = output.load()

        for y in range(rgba.height):
            for x in range(rgba.width):
                if alpha_pixels[x, y] < 128:
                    output_pixels[x, y] = 0
                else:
                    output_pixels[x, y] = pixels[x, y] + 1

        return output

    # Load background.
    background_frames, background_durations = load_frames(background_gif)

    # Verify background dimensions.
    for i, frame in enumerate(background_frames):
        if frame.size != screen_size:
            raise ValueError(
                f"Background frame {i} is {frame.size}, "
                f"expected {screen_size}."
            )

    bg_times = cumulative(background_durations)
    bg_cycle = bg_times[-1]

    # Load all overlays.
    loaded_overlays = []

    for overlay in overlays:
        frames, durations = load_frames(overlay["path"])

        times = cumulative(durations)

        loaded_overlays.append({
            "frames": frames,
            "durations": durations,
            "times": times,
            "cycle": times[-1],
            "position": overlay.get("position", (0, 0)),
        })

    # Calculate total animation duration.
    cycles = [bg_cycle] + [
        overlay["cycle"] for overlay in loaded_overlays
    ]

    total_time = cycles[0]

    for cycle in cycles[1:]:
        total_time = lcm(total_time, cycle)

    if total_time > 120_000:
        total_time = max(cycles)

    # Collect all frame boundaries.
    boundaries = {0, total_time}

    def add_boundaries(durations):
        t = 0

        while t < total_time:
            for duration in durations:
                t += duration

                if t < total_time:
                    boundaries.add(t)

    add_boundaries(background_durations)

    for overlay in loaded_overlays:
        add_boundaries(overlay["durations"])

    times = sorted(boundaries)

    output_frames = []
    output_durations = []

    # Composite all images in memory before saving.
    for start, end in zip(times[:-1], times[1:]):

        bg = frame_at(
            background_frames,
            bg_times,
            bg_cycle,
            start
        )

        canvas = bg.copy()

        # Draw each overlay.
        for overlay in loaded_overlays:
            fg = frame_at(
                overlay["frames"],
                overlay["times"],
                overlay["cycle"],
                start
            )

            x, y = overlay["position"]

            canvas.alpha_composite(
                fg,
                dest=(int(x), int(y))
            )

        output_frames.append(canvas)
        output_durations.append(end - start)

    if not output_frames:
        raise ValueError("Could not create output GIF.")

    # Convert frames to GIF format while preserving transparency.
    gif_frames = [
        convert_to_gif_frame(frame)
        for frame in output_frames
    ]

    # Save once after all compositing is complete.
    gif_frames[0].save(
        output_gif,
        save_all=True,
        append_images=gif_frames[1:],
        duration=output_durations,
        loop=0,
        transparency=0,
        disposal=2,
        optimize=False,
    )
