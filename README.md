# Academic Writer Hub (Antigravity Global Skill)

Orquestador central universal de **redacción académica, figuras científicas, presentaciones y auditoría documental** diseñado como skill global para Google Antigravity, con soporte dual (**Modo Quirúrgico** y **Modo PaperOrchestra multi-agente**).

Funciona con **cualquier archivo Word (`.docx`), manuscrito base (`.md`/`.tex`), datos/notas crudas, plantilla de estilos o manual institucional** que entregue el usuario, resolviendo solapamientos entre skills instaladas mediante una única skill autoritativa por intención.

---

## Modos de Ejecución (Selección Interactiva al Iniciar)

Al invocar la skill (si el usuario no indicó el modo previamente), el agente pregunta qué modo ejecutar:

1. **Modo Quirúrgico (por defecto):** ideal para tareas puntuales — redactar o pulir un capítulo, generar una figura específica, armar diapositivas o auditar un `.docx` contra una normativa.
2. **Modo PaperOrchestra (multi-agente *end-to-end*):** ideal para construir un paper o manuscrito completo a partir de datos/notas crudas o convertir una tesis en artículo publicable mediante el flujo de 5 roles (*Outline → Literature Review → Plotting → Section Writing → Content Refinement*), permitiendo elegir entre:
   - **Flujo nativo en Antigravity** (español o inglés; salida Word `.docx` o LaTeX `.tex` usando tus skills instaladas).
   - **Repositorio oficial `google-research/paper-orchestra`** (opcional, si está clonado localmente para papers en LaTeX en inglés).

---

## Estructura del Repositorio

```text
academic-writer-hub/
├── SKILL.md                  # Enrutador principal (pregunta de modo + Tabla de Decisión + duplicados)
├── references/
│   ├── writing.md            # Modo Quirúrgico (NeuroWriter → TinyStyler → StyleGuard) + Modo PaperOrchestra
│   ├── figures.md            # Estándares scientific-plotting (300 DPI, SVG/PDF, Okabe-Ito) + Mermaid/SVG
│   ├── slides.md             # Matriz de presentaciones (defensa, póster, Beamer/Reveal/Slidev)
│   └── pipeline.md           # Pipeline universal Word (.docx → PDF) y LaTeX/arXiv (incl. salida PaperOrchestra)
├── README.md
├── .gitignore
└── subir_a_github.bat        # Sincroniza desde la skill activa y sube cambios a GitHub
```

## Tabla de Enrutamiento Principal

| Intención | Skill / Referencia Autoritativa |
| :--- | :--- |
| **Generar paper/manuscrito completo desde datos crudos (PaperOrchestra)** | `references/writing.md` + `references/pipeline.md` (5 roles multi-agente) |
| **Redactar paper / tesis / capítulo (Modo Quirúrgico)** | `references/writing.md` (`NeuroWriter` → `TinyStyler` → `StyleGuard`) + `academic-paper-toolkit` |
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
