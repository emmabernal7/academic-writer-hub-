---
name: document-enhancer
description: "Enhance, restore, deskew, and upscale scanned or photographed documents and PDFs using computer vision and deep learning. Features: (1) Adaptive Document Clean: border detection, 4-point perspective warp/deskew, shadow removal, paper whitening, text sharpening, and ultra-compact 1-bit CCITT G4 PDF compression. (2) AI Neural Super-Resolution: 4x deep-learning upscaling via Real-ESRGAN (RRDBNet) with tiled inference for blurry or low-resolution document scans. (3) Full Restoration Pipeline: combines AI super-resolution with adaptive binarization for maximum legibility. Triggers: improve scan resolution, enhance scanned pdf, document super-resolution, mejorar resolucion documentos escaneados, restaurar pdf, limpiar escaneo, quitar sombras pdf, enderezar documento escaneado."
---

# Document Enhancer & Super-Resolution

Professional document restoration and super-resolution engine combining the computer vision deskew and adaptive thresholding of `pdf_enhancer` with the deep learning 4x super-resolution of `Real-ESRGAN`.

## Features

1. **🎨 Adaptive Document Cleaning & Deskew (`clean`)**:
   - Automatically detects document borders and corrects tilted / photographed documents using a 4-point perspective warp.
   - Vectorized adaptive Gaussian thresholding: transforms dark, yellowish, or shadowed scanner backgrounds into pure crisp white.
   - Retains pitch-black, sharp character strokes.
   - Median filter de-speckling to remove scan noise.
   - Ultra-compact output: saves multipage PDFs using 1-bit CCITT Group 4 fax compression (up to ~20x smaller file sizes).

2. **🔬 AI Neural Super-Resolution (`sr`)**:
   - Uses pre-trained `RealESRGAN_x4plus` (RRDBNet architecture with 23 residual-in-residual dense blocks).
   - 4x resolution upscaling: restores missing fine lines, edges, and blurry font glyphs on low-DPI or deteriorated scans.
   - Tiled inference engine: processes large documents seamlessly on CPU and GPU without running out of memory.

3. **⚡ Full Restoration Pipeline (`full`)**:
   - Chains Real-ESRGAN 4x Super-Resolution with adaptive deskew and contrast binarization for severely degraded or unreadable scans.

---

## Command Line Usage

Run the integrated CLI script using the Python environment in Miniconda3:

```powershell
python "%USERPROFILE%\.gemini\config\skills\document-enhancer\scripts\enhance.py" --input "documento.pdf" --output "documento_mejorado.pdf" --mode clean
```

### Modes

| Mode | Command Flag | Description | Best For |
| :--- | :--- | :--- | :--- |
| **Clean & Deskew** | `--mode clean` | Geometry deskew, shadow removal, pure white paper, 1-bit CCITT G4 | Standard scans with gray backgrounds, shadows, folds, or tilted pages |
| **Super-Resolution** | `--mode sr` | 4x Real-ESRGAN neural upscaling | Low-resolution, pixelated, or blurry document scans |
| **Full Restoration**| `--mode full` | 4x Super-Resolution + Geometry deskew + Adaptive binarization | Highly degraded, unreadable scans or low-res photographed documents |

### Additional Flags

- `--dpi <number>`: Rendering resolution for PDF inputs (e.g. `200`, `300`, `400`). Default: `200`.
- `--no-deskew`: Disables automatic 4-point border warping (maintains original framing).
- `--tile-size <number>`: Tile size for Real-ESRGAN inference (default: `256`, can be reduced to `128` or increased to `400`).

---

## Examples

### 1. Enhance and compress a scanned PDF:
```powershell
python "%USERPROFILE%\.gemini\config\skills\document-enhancer\scripts\enhance.py" -i "scan.pdf" -o "scan_limpio.pdf" --mode clean --dpi 300
```

### 2. 4x Super-Resolution on a blurry document image:
```powershell
python "%USERPROFILE%\.gemini\config\skills\document-enhancer\scripts\enhance.py" -i "recibo_borroso.jpg" -o "recibo_hd.png" --mode sr
```

### 3. Full restoration of photographed contract:
```powershell
python "%USERPROFILE%\.gemini\config\skills\document-enhancer\scripts\enhance.py" -i "contrato_foto.jpg" -o "contrato_restaurado.pdf" --mode full
```
