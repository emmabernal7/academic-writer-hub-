---
name: academic-writer-hub
description: >-
  Orquestador central universal de redacción académica, figuras científicas,
  presentaciones y auditoría documental con soporte dual (Modo Quirúrgico y Modo
  PaperOrchestra multi-agente). Activar cuando el usuario pida redactar
  paper/tesis/capítulo, trabajar sobre cualquier archivo Word (.docx) o manuscrito
  base, generar un artículo completo desde datos/notas crudas, convertir una tesis
  en paper, hacer figura/gráfico científico, presentación de defensa/póster, auditar
  estilo y normativa institucional, buscar bibliografía o DOI, compilar LaTeX/Word,
  procesar PDFs académicos o convertir Markdown en diapositivas.
---

# Academic Writer Hub

Centro universal de enrutamiento para producción científica, artículos indexados y trabajos de grado. Funciona con **cualquier archivo Word (`.docx`), manuscrito base (`.md`/`.tex`), datos crudos, plantilla de estilos o manual institucional** que entregue el usuario.

> **Regla de oro:** Una sola skill autoritativa por intención. Nunca mezcles skills duplicadas en la misma tarea ni asumas rutas fijas: trabaja siempre sobre los archivos y normas del proyecto activo.

## Pregunta Inicial Obligatoria (Selección de Modo)

Al iniciar una sesión con esta skill (salvo que el usuario ya haya indicado el modo de forma explícita), **pregunta siempre antes de ejecutar**:

1. **¿Qué modo de trabajo prefieres usar?**
   - **Modo Quirúrgico (por defecto):** tareas puntuales (editar un capítulo/sección, crear una figura o diapositivas, auditar estilo/formato de un `.docx`).
   - **Modo PaperOrchestra (multi-agente *end-to-end*):** construir un manuscrito o paper completo desde notas/datos crudos o convertir una tesis en artículo publicable mediante los 5 roles (*Outline → Literature Review → Plotting → Section Writing → Content Refinement*).
     - Si elige **PaperOrchestra**, preguntar además: **¿Flujo nativo con las skills instaladas** *(español o inglés, Word `.docx` o LaTeX `.tex`)* **o repositorio oficial `google-research/paper-orchestra`** *(LaTeX en inglés si está clonado en `<PAPER_ORCHESTRA_DIR>`)***?**
2. **¿Cuáles son tus archivos base (opcionales según la tarea)?** `<manuscrito_base>`, `<datos_o_notas_crudas>`, `<plantilla_estilos.docx>`, `<normativa_institucional>`.

## Tabla de Decisión

| Intención del usuario | Skill o referencia autoritativa | Orden de trabajo |
| :--- | :--- | :--- |
| **Generar paper/manuscrito completo desde datos crudos (Modo PaperOrchestra)** | [references/writing.md](references/writing.md) + [references/pipeline.md](references/pipeline.md) | 1) *Outline* → 2) *Literature Review* (`academic-paper-toolkit`) → 3) *Plotting* (`scientific-plotting`) → 4) *Section Writing* (Word o `latex-paper-assistant`) → 5) *Content Refinement* (*peer-review* + `TinyStyler`/`StyleGuard`) |
| **Redactar paper/tesis/capítulo (Modo Quirúrgico)** | [references/writing.md](references/writing.md) + `academic-paper-toolkit` | 1) Fuentes/DOI → 2) Borrador (`NeuroWriter` o redacción estructurada) → 3) Estilo (`TinyStyler`) → 4) Auditoría (`StyleGuard`) |
| **Auditar estilo y formato contra un manual o plantilla** | [references/writing.md](references/writing.md) + [references/pipeline.md](references/pipeline.md) | 1) Extraer/cargar reglas desde `<normativa_institucional>` → 2) Evaluar estilo (`TinyStyler`) → 3) Auditar estructura/formato (`StyleGuard`) |
| **Ensamblar manuscrito Word (`.docx`) y exportar PDF** | [references/pipeline.md](references/pipeline.md) | 1) Unificar capítulos en `.docx` → 2) Aplicar estilos desde `<plantilla_estilos.docx>` → 3) Actualizar índices y paginación → 4) Exportar PDF con marcadores |
| **Redactar o compilar paper en LaTeX / arXiv** | `latex-paper-assistant` | 1) Plantilla revista (`IEEEtran`/`elsarticle`/`acmart`) → 2) Tablas `booktabs` + `cleveref` → 3) Validar `.bib` → 4) Compilar/empaquetar |
| **Buscar papers, DOI, citas o sincronizar Zotero** | `academic-paper-toolkit` | 1) Consultar Crossref/Scholar → 2) Extraer metadatos y citas → 3) Descargar PDF / exportar BibTeX o Zotero |
| **Hacer figura/gráfico científico publicable** | `scientific-plotting` + [references/figures.md](references/figures.md) | 1) Definir revista/ancho de columna (Nature/IEEE/Science/Tesis) → 2) Aplicar `plot_styler.py` + Okabe-Ito → 3) Exportar SVG/PDF + PNG ≥ 300 DPI |
| **Crear esquema metodológico o diagrama de flujo** | `mermaid-diagrams` + [references/figures.md](references/figures.md) | 1) Elegir tipo (`flowchart`/`sequenceDiagram`) → 2) Validar sintaxis → 3) Si requiere geometría a medida, escalar a `svg-diagram` |
| **Crear ilustración conceptual / arte con IA** | `ai-image-generation` | 1) Confirmar que no es dato cuantitativo → 2) Generar ilustración conceptual → 3) Revisar fidelidad visual antes de insertar |
| **Presentación de defensa, seminario o congreso** | `scientific-slides` + [references/slides.md](references/slides.md) | 1) Guion narrativo por tiempo → 2) Insertar figuras originales → 3) Generar PPTX o Beamer → 4) Revisión visual |
| **Póster científico editable (`.pptx` para imprenta)** | `pptx-posters` + [references/slides.md](references/slides.md) | 1) Confirmar medidas/imprenta → 2) Manifest JSON + hashes SHA-256 → 3) Validar seguridad/contraste/DPI → 4) Construir `.pptx` |
| **Convertir Markdown a diapositivas técnicas** | `slidev` + [references/slides.md](references/slides.md) | 1) Crear deck Markdown/Vue → 2) Integrar KaTeX/Mermaid/código → 3) Previsualizar y exportar PDF/PPTX |
| **Presentación web interactiva HTML con KaTeX** | `revealjs-slides` + [references/slides.md](references/slides.md) | 1) Elegir modo CDN u offline → 2) Estructurar navegación 2D (anexos verticales) → 3) Exportar `?print-pdf` si aplica |
| **Editar, extraer texto o modificar `.pptx`/`.potx` existente** | `pptx` | 1) Inspeccionar (`thumbnail.py`/`markitdown`) → 2) Desempaquetar y editar OOXML → 3) Validar con `validate.py` |
| **Leer, anotar, unir, dividir, OCR o auditar PDF** | `pdfcraft` | 1) Abrir con MCP `pdfcraft` o CLI → 2) Ejecutar operación → 3) Verificar con `info` / `audit` / `render` |
| **Limpiar, enderezar o escalar escaneos borrosos** | `document-enhancer` | 1) Elegir modo (`clean`, `sr` Real-ESRGAN 4x, o `full`) → 2) Ejecutar `enhance.py` → 3) Pasar a `pdfcraft` si requiere OCR |

## Resolución de Duplicados (Reglas Fijas)

- **Defensa / charla científica** → `scientific-slides` *(desplaza a `ppt-master`, `dashi-ppt`, `theme-factory`)*
- **Póster científico** → `pptx-posters` *(desplaza a `pptx` y `ppt-master` para pósteres)*
- **Markdown → Slides** → `slidev` *(desplaza a `marp-slide`)*
- **Gráficos cuantitativos publicables** → `scientific-plotting` *(no usar `ai-image-generation` ni gráficos básicos de `pptx` para datos experimentales)*
- **Esquemas y diagramas metodológicos** → `mermaid-diagrams` *(usar `svg-diagram` solo si se necesita control vectorial a medida)*

## Referencias Especializadas

1. [references/writing.md](references/writing.md) — Modo Quirúrgico (`NeuroWriter` → `TinyStyler` → `StyleGuard`) y **Modo PaperOrchestra (5 agentes)**.
2. [references/figures.md](references/figures.md) — Estándares de revistas (`scientific-plotting`, 300 DPI, SVG/PDF, paletas accesibles) y diagramas (`mermaid-diagrams` / `svg-diagram`).
3. [references/slides.md](references/slides.md) — Matriz de selección de presentaciones (defensa, congreso, póster, Beamer/Reveal/Slidev) y mapa de skills desplazadas.
4. [references/pipeline.md](references/pipeline.md) — Pipeline universal de compilación Word (`.docx` → PDF) y salida LaTeX/arXiv desde PaperOrchestra.

## Protocolo de Ejecución

1. Ejecuta la **Pregunta Inicial Obligatoria** si el usuario no indicó aún el modo (**Quirúrgico** vs. **PaperOrchestra**) o faltan los archivos base.
2. Enruta la intención en la **Tabla de Decisión** y lee la referencia correspondiente en `references/` más el `SKILL.md` de la skill elegida.
3. Si se combinan dominios, respeta el orden: **Investigación → Esquema/Redacción/Refinamiento → Figuras → Pipeline Word/LaTeX → Presentación**.
4. Verifica siempre la salida antes de entregar al usuario (sin sobrescribir originales sin respaldo).
