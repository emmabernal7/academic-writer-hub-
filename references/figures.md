# Convenciones de Figuras Científicas y Diagramas

Esta referencia unifica la producción visual académica: **gráficos cuantitativos** con `scientific-plotting`, **esquemas y diagramas metodológicos** con `mermaid-diagrams` (y `svg-diagram` como respaldo vectorial), e **ilustraciones conceptuales** con `ai-image-generation`.

---

## 1. Gráficos Cuantitativos Publicables (`scientific-plotting`)

- **Skill autoritativa:** `scientific-plotting` (`~/.gemini/config/skills/scientific-plotting/SKILL.md`)
- **Helper Python incluido:** `~/.gemini/config/skills/scientific-plotting/scripts/plot_styler.py`

### Dimensiones y Tipografía por Formato

| Estándar | 1 Columna | 1.5 Columnas | 2 Columnas | Altura Máx. | Fuente | Tamaño de Fuente | Etiquetas de Panel |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **IEEE** | 88.9 mm (3.5 in) | — | 181.8 mm (7.16 in) | 228.6 mm | Times / Helvetica | 8–10 pt | **A, B, C** (negrita) |
| **Nature** | 89 mm (3.5 in) | 120–136 mm | 183 mm (7.2 in) | 247 mm | Arial / Helvetica | 5–7 pt (ejes), 8 pt (etiquetas) | **a, b, c** (minúscula negrita) |
| **Science** | 55 mm (2.2 in) | 120 mm | 178 mm (7.0 in) | 250 mm | Helvetica / Arial | 6–8 pt (cuerpo), 9 pt (panel) | **A, B, C** (negrita) |
| **Cell** | 85 mm (3.35 in) | 114 mm | 174 mm (6.85 in) | 235 mm | Arial / Helvetica | 6–8 pt | **A, B, C** (negrita) |
| **PNAS** | 87 mm (3.42 in) | — | 178 mm (7.0 in) | 225 mm | Arial / Helvetica | 6–8 pt | **A, B, C** (negrita) |
| **Tesis / Monografía (Carta / A4)** | ~150–160 mm (ancho útil) | — | — | ~200 mm | Times New Roman / Arial | 9–11 pt (legible al 100 %) | **(a), (b)** o **A, B** consistentes |

### Estándares Obligatorios de Exportación

1. **Vectorial primero (Vector-First):**
   - Exportar siempre gráficos de líneas, espectros, curvas cinéticas, dispersión y barras en **`.svg` y `.pdf`**.
   - Configurar `matplotlib.rcParams['pdf.fonttype'] = 42` y `svg.fonttype = 'none'` para mantener fuentes editables en Illustrator/Inkscape.
2. **Rasterizado de alta resolución (para inserción en Word `.docx` o mapas de calor densos):**
   - Exportar `.png` o `.tiff` a **mínimo 300 DPI** (600 DPI para arte lineal fino o espectros con picos estrechos).
3. **Paletas accesibles (Colorblind-Safe):**
   - **Discretas — Okabe-Ito (Wong):**
     `#0072B2` (azul), `#D55E00` (bermellón), `#009E73` (verde), `#E69F00` (naranja), `#56B4E9` (celeste), `#CC79A7` (púrpura).
   - **Continuas (mapas de calor / superficies):** `viridis`, `cividis`, `plasma`, `magma`. **Prohibido usar `jet` o arcoíris (`rainbow`).**
   - Complementar el color con marcadores distintos (`o`, `s`, `^`, `D`) o tipos de trazo (`-`, `--`, `:`) para garantizar legibilidad en escala de grises.
4. **Proporción tinta-datos (Data-Ink Ratio):**
   - Eliminar bordes superior y derecho (`axes.spines.top = False`, `axes.spines.right = False`), salvo cuando se requieran ejes secundarios o caja cerrada de revista.
   - Rejillas suaves opcionales (`#e0e0e0`, `linewidth=0.5`); leyendas sin recuadro (`frameon=False`).
   - Ejes siempre con magnitud y unidad en formato científico estándar (SI).

### Patrón Rápido con `plot_styler.py`

```python
import os, sys
from pathlib import Path

sys.path.append(str(Path.home() / ".gemini/config/skills/scientific-plotting/scripts"))
from plot_styler import set_publication_style, create_figure, add_panel_label, save_figure, OKABE_ITO

set_publication_style(journal="ieee", base_fontsize=9)
fig, ax = create_figure(nrows=1, ncols=1, journal="ieee", column="single", aspect=1.35)
# ... trazar datos experimentales con OKABE_ITO ...
os.makedirs("figures", exist_ok=True)
save_figure(fig, "figures/figure_2", dpi=300, formats=["pdf", "svg", "png"])
```

---

## 2. Esquemas Metodológicos y Diagramas

### Opción Primaria: `mermaid-diagrams`
- **Skill autoritativa:** `mermaid-diagrams` (`~/.gemini/config/skills/mermaid-diagrams/SKILL.md`)
- **Cuándo usar:** Protocolos experimentales paso a paso (`flowchart TD` / `LR`), flujos de caracterización, arquitecturas de sistemas/pipelines, máquinas de estado (`stateDiagram-v2`) y secuencias (`sequenceDiagram`).
- **Buenas prácticas:**
  - Entrecomillar etiquetas con paréntesis, corchetes o unidades: `A["Preparación de muestra (25 °C, pH 7.4)"]`.
  - Usar `subgraph` para separar fases metodológicas (ej.: *Preparación*, *Caracterización*, *Evaluación*).

### Opción Secundaria (Vectorial a Medida): `svg-diagram`
- **Skill de respaldo:** `svg-diagram` (`~/.gemini/config/skills/svg-diagram/SKILL.md`)
- **Cuándo escalar aquí:** Cuando Mermaid no cubre la geometría exacta requerida (esquemas experimentales en capas, montajes de laboratorio, cajas con alineación exacta o leyendas externas en `.svg` para insertar en Word/LaTeX).
- **Reglas clave:** Nunca solapar texto sobre líneas/cajas, mantener 25–30 px entre bloques hermanos, márgenes de `viewBox` de 20–25 px y guardar el `.svg` en `assets/` (sin XML inline).

---

## 3. Ilustraciones Conceptuales (`ai-image-generation`)

- **Skill:** `ai-image-generation` (`~/.gemini/config/skills/ai-image-generation/SKILL.md`, vía CLI `belt`).
- **Regla estricta:** Usar **solo** para portadas, resúmenes gráficos (*graphical abstracts*) o ilustraciones conceptuales no cuantitativas. **Nunca** usar IA generativa para dibujar curvas experimentales, espectros ni barras con valores numéricos.

> **Nota para química o biología estructural:** Si la figura es una estructura química 2D o mecanismo de reacción, delegar a la skill especializada del dominio (p. ej., `rdkit-general` para estilo ACS 1996 / `.cdxml` / `.svg` o `pymol` / visor molecular para 3D).
