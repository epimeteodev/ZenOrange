#!/usr/bin/env python3
"""
glitch_gif.py - turn an image into a short, looping glitch animation (GIF).

Usage:
    python glitch_gif.py input.jpg glitch.gif
    python glitch_gif.py photo.png out.gif --frames 30 --width 320 --intensity 0.8 --seed 7

Requires:
    pip install pillow
"""
import argparse
import random

from PIL import Image, ImageChops, ImageOps


def shift_slices(img, rng, intensity):
    """Cut random horizontal bands and push them sideways."""
    out = img.copy()
    w, h = img.size
    max_dx = int(w * 0.25 * intensity)
    for _ in range(rng.randint(2, 2 + int(12 * intensity))):
        y = rng.randrange(h)
        bh = rng.randint(2, max(3, int(h * 0.08 * intensity) + 3))
        dx = rng.randint(-max_dx, max_dx)
        band = img.crop((0, y, w, min(h, y + bh)))
        out.paste(band, (dx, y))
    return out


def channel_shift(img, rng, intensity):
    """Offset the red and blue channels to mimic chromatic aberration."""
    m = max(1, int(8 * intensity))
    r, g, b = img.split()
    r = ImageChops.offset(r, rng.randint(-m, m), rng.randint(-m, m))
    b = ImageChops.offset(b, rng.randint(-m, m), rng.randint(-m, m))
    return Image.merge("RGB", (r, g, b))


def block_noise(img, rng, intensity):
    """Copy random rectangles to other spots, sometimes inverted."""
    out = img.copy()
    w, h = img.size
    for _ in range(rng.randint(1, 1 + int(6 * intensity))):
        bw = rng.randint(max(1, w // 10), max(2, w // 3))
        bh = rng.randint(max(1, h // 20), max(2, h // 6))
        sx = rng.randrange(w - bw + 1)
        sy = rng.randrange(h - bh + 1)
        dx = rng.randrange(w - bw + 1)
        dy = rng.randrange(h - bh + 1)
        block = img.crop((sx, sy, sx + bw, sy + bh))
        if rng.random() < 0.3:
            block = ImageOps.invert(block)
        out.paste(block, (dx, dy))
    return out


def make_frame(base, rng, intensity):
    """Apply a random mix of glitch effects to the base image."""
    frame = base
    if rng.random() < 0.8:
        frame = shift_slices(frame, rng, intensity)
    if rng.random() < 0.5:
        frame = channel_shift(frame, rng, intensity)
    if rng.random() < 0.4:
        frame = block_noise(frame, rng, intensity)
    return frame


def main():
    p = argparse.ArgumentParser(description="Create a glitch animation GIF from an image.")
    p.add_argument("input", help="input image (png, jpg, etc.)")
    p.add_argument("output", help="output GIF path")
    p.add_argument("--frames", type=int, default=24, help="number of frames (default: 24)")
    p.add_argument("--width", type=int, default=480, help="max width in pixels (default: 480)")
    p.add_argument("--duration", type=int, default=80, help="milliseconds per frame (default: 80)")
    p.add_argument("--intensity", type=float, default=0.6, help="glitch strength, 0 to 1 (default: 0.6)")
    p.add_argument("--seed", type=int, default=None, help="random seed for repeatable output")
    args = p.parse_args()

    rng = random.Random(args.seed)
    img = Image.open(args.input).convert("RGB")

    if img.width > args.width:
        new_h = round(img.height * args.width / img.width)
        img = img.resize((args.width, new_h), Image.LANCZOS)

    intensity = min(1.0, max(0.0, args.intensity))
    # First frame is the clean image so the loop starts from the original.
    frames = [img] + [make_frame(img, rng, intensity) for _ in range(max(1, args.frames) - 1)]

    frames[0].save(
        args.output,
        save_all=True,
        append_images=frames[1:],
        duration=args.duration,
        loop=0,
    )
    print(f"Saved {len(frames)} frames to {args.output}")


if __name__ == "__main__":
    main()
