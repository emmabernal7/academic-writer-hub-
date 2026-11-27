# Academic Writer Hub (Antigravity Global Skill)

Orquestador central universal de **redacción académica, figuras científicas, presentaciones y auditoría documental** diseñado como skill global para Google Antigravity.

Funciona con **cualquier archivo Word (`.docx`), manuscrito base (`.md`/`.tex`), plantilla de estilos o manual institucional** que entregue el usuario, resolviendo solapamientos entre skills instaladas mediante una única skill autoritativa por intención.

---

## Estructura del Repositorio

```text
academic-writer-hub/
├── SKILL.md                  # Enrutador principal (Tabla de Decisión + resolución de duplicados)
├── references/
│   ├── writing.md            # Flujo universal de redacción y auditoría (NeuroWriter → TinyStyler → StyleGuard)
│   ├── figures.md            # Estándares scientific-plotting (300 DPI, SVG/PDF, Okabe-Ito) + Mermaid/SVG
│   ├── slides.md             # Matriz de presentaciones (defensa, póster, Beamer/Reveal/Slidev)
│   └── pipeline.md           # Pipeline universal Word (.docx) → estilos → índices → exportación PDF
├── README.md
├── .gitignore
└── subir_a_github.bat        # Sincroniza desde la skill activa y sube cambios a GitHub
```

## Tabla de Enrutamiento Principal

| Intención | Skill / Referencia Autoritativa |
| :--- | :--- |
| **Redactar paper / tesis / capítulo (Word o texto base)** | `references/writing.md` (`NeuroWriter` → `TinyStyler` → `StyleGuard`) + `academic-paper-toolkit` |
| **Auditar estilo y formato contra manual o plantilla** | `references/writing.md` + `references/pipeline.md` (`TinyStyler` + `StyleGuard`) |
| **Ensamblar manuscrito Word (`.docx`) y exportar PDF** | `references/pipeline.md` |
| **Paper o manuscrito en LaTeX / arXiv** | `latex-paper-assistant` |
| **Buscar bibliografía, DOI o sincronizar Zotero** | `academic-paper-toolkit` |
| **Hacer figura / gráfico científico publicable** | `scientific-plotting` + `references/figures.md` |
| **Esquemas y diagramas metodológicos** | `mermaid-diagrams` *(respaldo vectorial: `svg-diagram`)* |
| **Ilustración conceptual / arte con IA** | `ai-image-generation` |
| **Presentación de defensa / congreso** | `scientific-slides` + `references/slides.md` |
| **Póster científico editable (`.pptx`)** | `pptx-posters` |
| **Convertir Markdown a slides** | `slidev` |
| **Presentación web interactiva HTML/KaTeX** | `revealjs-slides` |
| **Editar `.pptx` / `.potx` existente** | `pptx` |
| **Procesar, anotar, OCR o auditar PDF** | `pdfcraft` *(limpieza previa de escaneos: `document-enhancer`)* |

## Instalación en Antigravity

Copia `SKILL.md` y la carpeta `references/` dentro de tu directorio global de skills de Antigravity:

```powershell
$target = "$env:USERPROFILE\.gemini\config\skills\academic-writer-hub"
New-Item -ItemType Directory -Force -Path $target | Out-Null
Copy-Item -Path ".\SKILL.md", ".\references" -Destination $target -Recurse -Force
```

Antigravity descubrirá automáticamente la skill `academic-writer-hub` en la siguiente sesión o subagente.
