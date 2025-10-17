#!/usr/bin/env python3
"""
qr_from_uri.py
Generate a QR code image from a URI.

Usage (CLI):
    python qr_from_uri.py "https://example.com" out.png
    python qr_from_uri.py "mailto:you@example.com" out.svg --svg
"""
import sys
from pathlib import Path
import argparse

def generate_png(uri: str, out_path: str, box_size: int = 10, border: int = 4,
                 error_correction='M', fill_color='black', back_color='white'):
    import qrcode
    from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H

    ec_map = {'L': ERROR_CORRECT_L, 'M': ERROR_CORRECT_M, 'Q': ERROR_CORRECT_Q, 'H': ERROR_CORRECT_H}
    ec = ec_map.get(error_correction.upper(), ERROR_CORRECT_M)

    qr = qrcode.QRCode(
        error_correction=ec,
        box_size=box_size,
        border=border,
    )
    qr.add_data(uri)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color)
    img.save(out_path)
    return out_path

def generate_svg_with_segno(uri: str, out_path: str, scale: int = 4, border: int = 4, error: str = 'M'):
    # segno produces compact, standards-compliant SVG and supports masks/quiet zones.
    import segno
    qr = segno.make(uri, error=error)
    qr.save(out_path, scale=scale, border=border)
    return out_path

def main():
    p = argparse.ArgumentParser(description="Generate QR code from URI.")
    p.add_argument('uri', help='URI or text to encode into the QR code')
    p.add_argument('out', help='Output file path (png or svg)')
    p.add_argument('--box-size', type=int, default=10, help='box size for PNG (pixels per QR module)')
    p.add_argument('--border', type=int, default=4, help='border (quiet zone) in modules')
    p.add_argument('--error', default='M', choices=['L','M','Q','H'], help='error correction level')
    p.add_argument('--svg', action='store_true', help='force SVG output via segno (if segno installed)')
    args = p.parse_args()

    out_path = Path(args.out)
    ext = out_path.suffix.lower()
    if args.svg or ext == '.svg':
        try:
            generate_svg_with_segno(args.uri, str(out_path), scale=args.box_size, border=args.border, error=args.error)
            print(f"Saved SVG to {out_path}")
        except Exception as e:
            print("SVG generation failed (segno may be missing). Falling back to PNG. Error:", e)
            # fallback to png
            png_out = out_path.with_suffix('.png')
            generate_png(args.uri, str(png_out), box_size=args.box_size, border=args.border, error_correction=args.error)
            print(f"Saved PNG to {png_out}")
    else:
        generate_png(args.uri, str(out_path), box_size=args.box_size, border=args.border, error_correction=args.error)
        print(f"Saved PNG to {out_path}")

if __name__ == '__main__':
    main()
