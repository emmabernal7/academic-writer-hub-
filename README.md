# Academic Writer Hub (Antigravity Global Skill)

Orquestador central universal de **redacción académica, figuras científicas, presentaciones y auditoría documental** para Google Antigravity, con soporte dual (**Modo Quirúrgico** y **Modo PaperOrchestra multi-agente**) e **instalador automático de sus 13 skills activas**.

Funciona con **cualquier archivo Word (`.docx`), manuscrito base (`.md`/`.tex`), datos/notas crudas, plantilla de estilos o manual institucional**, resolviendo solapamientos mediante una única skill autoritativa por intención.

---

## Instalación Automática (1 Comando)

Clona el repositorio y ejecuta el instalador (instala `academic-writer-hub`, copia las 6 skills personalizadas incluidas, descarga automáticamente las 7 skills públicas upstream vía `npx skills` y te pregunta si deseas clonar **Google PaperOrchestra**, `TinyStyler`, `StyleGuard` o `NeuroWriter`):

```powershell
git clone https://github.com/emmabernal7/academic-writer-hub-.git
cd academic-writer-hub-
.\install.ps1
```

*(También puedes hacer doble clic en `install.bat`. Para modo desatendido: `.\install.ps1 -SkipOptional` o `.\install.ps1 -IncludePaperOrchestra`.)*

---

## Modos de Ejecución (Pregunta Inicial Interactiva)

Al iniciar la skill (si no indicaste el modo previamente), el agente pregunta:

1. **Modo Quirúrgico (por defecto):** tareas puntuales (editar un capítulo/sección, crear una figura o diapositivas, auditar formato/estilo de un `.docx`).
2. **Modo PaperOrchestra (multi-agente *end-to-end*):** generar un paper o manuscrito completo desde datos/notas crudas o convertir una tesis en artículo publicable mediante los 5 roles (*Outline → Literature Review → Plotting → Section Writing → Content Refinement*), eligiendo entre:
   - **Flujo nativo en Antigravity** (español o inglés; Word `.docx` o LaTeX `.tex`, sin dependencias externas).
   - **Repositorio oficial [`google-research/paper-orchestra`](https://github.com/google-research/paper-orchestra)** (opcional; puede clonarse durante `install.ps1`).

---

## Ecosistema de 17 Skills Evaluadas (13 Activas + 4 Desplazadas)

### A. 7 Skills Públicas Upstream (descargadas automáticamente por `install.ps1`)
| Skill | Origen Oficial | Función Asignada |
| :--- | :--- | :--- |
| `scientific-slides` | `K-Dense-AI/scientific-agent-skills` | Presentaciones de defensa, seminarios y congresos (PPTX / Beamer) |
| `pptx-posters` | `K-Dense-AI/scientific-agent-skills` | Pósteres científicos editables (`.pptx`) con auditoría de imprenta |
| `slidev` | `antfu/skills` | Markdown → diapositivas técnicas (Vue, KaTeX, Mermaid) |
| `pptx` | `anthropics/skills` | Lectura, edición OOXML y validación de `.pptx` / `.potx` existentes |
| `mermaid-diagrams` | `softaworks/agent-toolkit` | Esquemas metodológicos y diagramas de flujo |
| `svg-diagram` | `bybit-exchange/svg-diagram` | Diagramas vectoriales SVG a medida (respaldo de Mermaid) |
| `ai-image-generation` | `inference-sh/skills` | Ilustraciones conceptuales / *graphical abstracts* (no cuantitativos) |

### B. 6 Skills Personalizadas Incluidas (`bundled-skills/`, instaladas por `install.ps1`)
| Skill | Función Asignada |
| :--- | :--- |
| `academic-paper-toolkit` | Búsqueda Crossref/Scholar/ORCID/Scopus, DOI, citas y Zotero |
| `latex-paper-assistant` | Redacción, tablas `booktabs`, BibTeX, compilación y empaquetado arXiv |
| `scientific-plotting` | Gráficos publicables (Nature/IEEE/Science/Cell/PNAS, ≥ 300 DPI, SVG/PDF) |
| `revealjs-slides` | Presentaciones web interactivas HTML con KaTeX y navegación 2D |
| `pdfcraft` | Lectura, OCR, edición, anotación y auditoría de PDFs |
| `document-enhancer` | Limpieza, enderezado y super-resolución 4x (Real-ESRGAN) de escaneos |

### C. 4 Skills Duplicadas Desplazadas (no se instalan por defecto)
`ppt-master` (→ `scientific-slides` + `pptx`), `dashi-ppt` (→ `scientific-slides` / `revealjs-slides`), `marp-slide` (→ `slidev`) y `theme-factory` (→ paletas de `scientific-slides` / `scientific-plotting`).

### D. Repositorios Externos Opcionales (no son skills; clonables en `install.ps1`)
- **[Google PaperOrchestra](https://github.com/google-research/paper-orchestra)** — Pipeline oficial multi-agente en LaTeX.
- **[TinyStyler](https://github.com/zacharyhorvitz/TinyStyler)** — Evaluación/transferencia de estilo textual.
- **[StyleGuard](https://github.com/antiv/styleguard)** — Auditoría de formato Word contra manuales institucionales.
- **[NeuroWriter](https://github.com/albarji/neurowriter)** — Generación neuronal de borradores.

---

## Estructura del Repositorio

```text
academic-writer-hub/
├── SKILL.md                  # Enrutador principal (pregunta de modo + Tabla de Decisión)
├── references/
│   ├── writing.md            # Modo Quirúrgico + Modo PaperOrchestra (5 agentes)
│   ├── figures.md            # Estándares scientific-plotting + Mermaid/SVG
│   ├── slides.md             # Matriz de presentaciones y skills desplazadas
│   └── pipeline.md           # Pipeline universal Word (.docx → PDF) y LaTeX/arXiv
├── bundled-skills/           # 6 skills personalizadas portables
├── dependencies.json         # Manifiesto de las 13 skills activas + 4 repos opcionales
├── install.ps1 / install.bat # Instalador automático interactivo
├── subir_a_github.bat        # Sincroniza SKILL.md + references/ y sube a GitHub
└── README.md
```
