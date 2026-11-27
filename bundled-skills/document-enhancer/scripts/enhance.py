import os
import sys
import argparse
from PIL import Image, ImageOps

# Add scripts directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

import pypdfium2 as pdfium
from doc_cleaner import clean_scanned_page
from rrdbnet import RealESRGANUpscaler

def is_pdf(path):
    return path.lower().endswith(".pdf")

def load_image(path):
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
            rgba = img.convert("RGBA")
            flat = Image.new("RGB", rgba.size, (255, 255, 255))
            flat.paste(rgba, mask=rgba)
            return flat
        return img.convert("RGB")

def iter_source_pages(input_path, dpi):
    if is_pdf(input_path):
        with pdfium.PdfDocument(input_path) as doc:
            for idx, page in enumerate(doc):
                pil_page = page.render(scale=dpi / 72.0).to_pil().convert("RGB")
                yield idx, len(doc), pil_page
    else:
        img = load_image(input_path)
        yield 0, 1, img

def process_document(input_path, output_path, mode="clean", dpi=200, deskew=True, tile_size=256):
    """
    Modes:
      - 'clean': Border detection, deskew, shadow removal, adaptive thresholding (1-bit CCITT G4).
      - 'sr': 4x AI Neural Super-Resolution via Real-ESRGAN (ideal for blurry text/photos).
      - 'full': 4x Super-Resolution followed by Adaptive Document Cleanup & Deskew.
    """
    upscaler = None
    if mode in ("sr", "full"):
        print(f"Loading Real-ESRGAN 4x Super-Resolution model (tile_size={tile_size})...")
        upscaler = RealESRGANUpscaler(tile_size=tile_size)

    output_pages = []
    print(f"Processing '{input_path}' (mode={mode}, dpi={dpi})...")

    for idx, total, page_img in iter_source_pages(input_path, dpi):
        print(f" -> Processing page {idx + 1}/{total} (original size: {page_img.size})...")
        
        if mode == "clean":
            enhanced = clean_scanned_page(page_img, dpi=dpi, deskew=deskew, binarize=True)
        elif mode == "sr":
            enhanced = upscaler.enhance(page_img)
        elif mode == "full":
            sr_img = upscaler.enhance(page_img)
            # Higher DPI calculation since resolution was multiplied by 4
            effective_dpi = dpi * 2
            enhanced = clean_scanned_page(sr_img, dpi=effective_dpi, deskew=deskew, binarize=True)
        else:
            raise ValueError(f"Unknown mode: {mode}")

        output_pages.append(enhanced)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    # Save output
    out_lower = output_path.lower()
    if out_lower.endswith(".pdf"):
        first_page = output_pages[0]
        extra_pages = output_pages[1:] if len(output_pages) > 1 else []
        # If pages are 1-bit, Pillow automatically uses CCITT Group 4 compression for ultra compact PDFs
        first_page.save(output_path, save_all=True, append_images=extra_pages)
        print(f"Successfully saved enhanced PDF to: {output_path} ({len(output_pages)} pages)")
    else:
        if len(output_pages) == 1:
            output_pages[0].save(output_path)
            print(f"Successfully saved enhanced image to: {output_path}")
        else:
            base, ext = os.path.splitext(output_path)
            for i, p in enumerate(output_pages):
                page_out = f"{base}_page{i+1}{ext}"
                p.save(page_out)
                print(f"Saved page {i+1} to: {page_out}")

def main():
    parser = argparse.ArgumentParser(description="Document Enhancer & Super-Resolution Suite")
    parser.add_argument("--input", "-i", required=True, help="Path to input PDF or image file")
    parser.add_argument("--output", "-o", required=True, help="Path to output PDF or image file")
    parser.add_argument("--mode", "-m", choices=["clean", "sr", "full"], default="clean",
                        help="'clean' (adaptive deskew/shadow removal), 'sr' (AI 4x super-resolution), 'full' (sr + clean)")
    parser.add_argument("--dpi", "-d", type=int, default=200, help="Rendering DPI for PDF inputs (default: 200)")
    parser.add_argument("--no-deskew", action="store_true", help="Disable automatic skew and perspective correction")
    parser.add_argument("--tile-size", type=int, default=256, help="Tile size for Real-ESRGAN inference (default: 256)")

    args = parser.parse_args()
    process_document(
        input_path=args.input,
        output_path=args.output,
        mode=args.mode,
        dpi=args.dpi,
        deskew=not args.no_deskew,
        tile_size=args.tile_size
    )

if __name__ == "__main__":
    main()
