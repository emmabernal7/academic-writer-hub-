# Guía de Selección de Presentaciones y Pósteres

Esta referencia resuelve los solapamientos entre las distintas skills de presentaciones, asignando **una única skill primaria por objetivo académico** y dejando documentadas las skills desplazadas.

---

## Matriz de Decisión por Objetivo

| Objetivo | Skill Asignada | Ubicación Relativa | Formatos de Salida | Cuándo Elegirla |
| :--- | :--- | :--- | :--- | :--- |
| **Defensa de tesis / seminario / congreso** | **`scientific-slides`** | `~/.gemini/config/skills/scientific-slides/SKILL.md` | `.pptx`, LaTeX Beamer (`.tex`/`.pdf`), PDF visual | Presentaciones orales académicas (5–60 min), defensas de trabajo de grado, seminarios de investigación con citas y figuras experimentales originales. |
| **Póster científico de congreso** | **`pptx-posters`** | `~/.gemini/config/skills/pptx-posters/SKILL.md` | `.pptx` (1 diapositiva sin macros) | Pósteres editables para imprenta con control estricto de dimensiones físicas, sangrado (*bleed*), DPI, contraste sRGB, trazabilidad SHA-256 y seguridad OOXML. |
| **Markdown → Diapositivas técnicas/docentes** | **`slidev`** | `~/.gemini/config/skills/slidev/SKILL.md` | SPA Web, PDF, PPTX | Clases, talleres, presentaciones técnicas escritas en Markdown con bloques de código, ecuaciones LaTeX y diagramas Mermaid integrados. |
| **Presentación web interactiva (HTML + KaTeX + 2D)** | **`revealjs-slides`** | `~/.gemini/config/skills/revealjs-slides/SKILL.md` | HTML autocontenido / offline, `?print-pdf` | Defensas o charlas científicas en navegador que requieren navegación 2D (anexos `S1`, `S2` en vertical para preguntas del jurado), zoom interactivo (`Alt`+clic) y modo presentador (`S`). |
| **Editar o extraer contenido de un `.pptx`/`.potx` existente** | **`pptx`** | `~/.gemini/config/skills/pptx/SKILL.md` | `.pptx`, `.potx` | Modificar diapositivas en un deck existente, rellenar una plantilla institucional `.potx`, inspeccionar miniaturas (`thumbnail.py`) o validar OOXML (`validate.py`). |

---

## Flujo Recomendado para Defensa Académica (`scientific-slides`)

1. **Planificación narrativa y tiempos:**
   - Defensa estándar (20–30 min): ~1 diapositiva por minuto + 5–10 diapositivas de respaldo (*backup slides*) para preguntas del jurado (datos completos, tablas estadísticas, análisis complementarios).
   - Estructura académica recomendada: Portada institucional → Planteamiento y Objetivos → Marco teórico / Antecedentes → Metodología (diagrama con `mermaid-diagrams`) → Resultados y Discusión (figuras originales de `scientific-plotting` sin distorsión) → Conclusiones → Agradecimientos / Preguntas.
2. **Integridad científica:**
   - Insertar las **figuras experimentales originales** (alta resolución, ≥ 300 DPI) sin redibujarlas con IA generativa.
   - Mantener texto mínimo por diapositiva (viñetas como guías visuales, explicación detallada en notas del orador).
   - Incluir citas en pie de diapositiva `(Autor et al., Año)` para antecedentes y valores de referencia.
3. **Formato de salida según contexto:**
   - **PowerPoint editable (`.pptx`):** Recomendado para defensas universitarias presenciales y edición de último minuto (flujo `PptxGenJS` / `python-pptx`).
   - **LaTeX Beamer (`.tex` → `.pdf`):** Recomendado cuando predominan ecuaciones complejas y compilación tipográfica uniforme.
   - **Validación:** Renderizar a PDF/imágenes para verificar solapamientos, legibilidad de ejes y consistencia tipográfica antes de entregar.

---

## Skills Desplazadas / Duplicadas (No Usar por Defecto)

Estas skills pueden permanecer instaladas como respaldo, pero **no deben seleccionarse automáticamente** cuando la hub esté activa (son candidatas a desinstalación posterior):

| Skill Desplazada | Reemplazada por | Motivo de Desplazamiento |
| :--- | :--- | :--- |
| `ppt-master` | `scientific-slides` (creación académica) / `pptx` (edición nativa) | Flujo corporativo pesado con puerta bloqueante propia; redundante frente a `scientific-slides` + `pptx`. |
| `dashi-ppt` | `scientific-slides` / `revealjs-slides` | Plantillero HTML orientado a presentaciones corporativas; solapa con `revealjs-slides` y `scientific-slides`. |
| `marp-slide` | `slidev` | Ambas convierten Markdown en slides; `slidev` ofrece mejor soporte para LaTeX, Mermaid, componentes y exportación. |
| `theme-factory` | Paletas de `scientific-slides` / `scientific-plotting` | Decorador genérico de paletas/fuentes; las paletas científicas y académicas ya están cubiertas por `scientific-slides` y `scientific-plotting`. |
