# Pipeline Universal de Compilación (Word `.docx` / LaTeX → PDF)

Esta referencia define el flujo reproducible para ensamblar, estilizar, indexar y exportar **cualquier manuscrito, tesis o artículo** a partir de los archivos base entregados por el usuario o generados por el **Modo PaperOrchestra**, sin depender de rutas ni nombres fijos.

---

## Entradas del Usuario

Identificar al inicio de la ejecución:
- **Archivo base o capítulos fuente:** `<manuscrito_base.docx>`, `<manuscrito_base.tex>` o carpeta `<carpeta_capitulos>/`.
- **Plantilla de estilos (opcional):** `<plantilla_estilos.docx>` (Word) o clase/plantilla `.cls`/`.tex` (LaTeX).
- **Manual o preset de reglas (opcional):** `<normativa.pdf|.md>` o `<rules_id>` para auditoría con `StyleGuard`.
- **Carpeta de salida:** `<directorio_salida>/` (manteniendo siempre intacto el archivo original o creando una copia `*_backup`).

---

## Ruta A — Pipeline Word (`.docx`) y Exportación PDF

### Prerrequisitos
- **Python 3.10+** con `python-docx` (y `pywin32` en Windows si se automatiza Microsoft Word para repaginación, campos e índices).
- **Motor de maquetación y exportación PDF:** Microsoft Word (`win32com.client`) en Windows, o LibreOffice (`soffice --headless --convert-to pdf`) en entornos sin Word.
- **Archivos cerrados:** Cerrar `<manuscrito_base.docx>` y su PDF destino antes de ejecutar scripts de escritura para evitar bloqueos (`PermissionError` / `COM Error`).

### Secuencia en 4 Etapas

#### Etapa 1 — Ensamblaje y limpieza estructural (`.docx`)
- Integrar preliminares (portada, resumen, dedicatoria/agradecimientos), capítulos, tablas, figuras y bibliografía en `<manuscrito_maestro.docx>` (o trabajar sobre una copia del `<manuscrito_base.docx>`).
- Preservar saltos de sección (`w:sectPr`) para separar numeración romana (preliminares) y arábiga (cuerpo).
- Asegurar encabezados con estilos reales (`Heading 1`–`3` / `Título 1`–`3`) y leyendas uniformes (`Figura N.` / `Tabla N.`).

#### Etapa 2 — Transferencia y unificación de estilos Word
- Sincronizar estilos (`Normal`, `Heading 1`–`4`, `Figura`, `Tabla`, `TDC 1`–`3`, citas) y configuración de página (Carta/A4 y márgenes de `<normativa>`) desde `<plantilla_estilos.docx>` hacia `<manuscrito_maestro.docx>`.
- **Alternativa con `StyleGuard`:**
  ```powershell
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    format --input "<manuscrito_maestro.docx>" --rules-id "<rules_id>" --out "<manuscrito_estilizado.docx>"
  ```

#### Etapa 3 — Repaginación e índices automáticos (TDC, Tablas y Figuras)
- Abrir `<manuscrito_maestro.docx>` en `Word.Application` (`Visible = False`), ejecutar `doc.Repaginate()` y `doc.Fields.Update()` (y `Update()` sobre cada tabla de contenido/figuras).
- Si los índices se generan programáticamente, extraer el número de página real con `p.Range.Information(3)` (`wdActiveEndPageNumber`) tras repaginar.
- Guardar y cerrar limpiamente el documento y la instancia de Word (`word.Quit()`).

#### Etapa 4 — Exportación a PDF final con marcadores de navegación
- **Microsoft Word (`win32com.client`):** `doc.ExportAsFixedFormat(...)` con `ExportFormat = 17` (`wdExportFormatPDF`), `OptimizeFor = 0` (impresión), `CreateBookmarks = 1` (`wdExportCreateHeadingBookmarks`), `DocStructureTags = True` e `IncludeDocProps = True`.
- **LibreOffice (alternativa multiplataforma):**
  ```powershell
  soffice --headless --convert-to pdf --outdir "<directorio_salida>" "<manuscrito_maestro.docx>"
  ```

---

## Ruta B — Pipeline LaTeX / arXiv (Artículos y Salida de Modo PaperOrchestra)

Cuando el destino del manuscrito (o de la **Etapa 4–5 del Modo PaperOrchestra** en [writing.md](writing.md)) sea un artículo científico en LaTeX:
1. **Validar bibliografía:** ejecutar `latex-paper-assistant` (`latex_tools.py validate-bib <references.bib>`) para detectar llaves duplicadas o caracteres `&` sin escapar.
2. **Verificar figuras:** confirmar que todas las figuras referenciadas con `\includegraphics` existan en formato vectorial (`.pdf`/`.svg`) o raster ≥ 300 DPI según [figures.md](figures.md).
3. **Compilar sin errores:** ejecutar `latex_tools.py compile <main.tex>` y resolver advertencias de referencias indefinidas o `Overfull \hbox`.
4. **Empaquetar envío (opcional):** generar paquete limpio para arXiv/revista con `latex_tools.py arxiv <main.tex> --output submission.zip`.

---

## Auditoría Post-Compilación (Verificación Obligatoria para Ambas Rutas)

1. **Verificación normativa sobre `.docx` (`StyleGuard`, si aplica):**
   ```powershell
   & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
     structure "<manuscrito_maestro.docx>" --rules-id "<rules_id>"
   ```
2. **Inspección visual y estructural sobre `.pdf` (`pdfcraft`):**
   - Ejecutar `doc_info` / `pdfcraft-cli info "<manuscrito_maestro.pdf>"` para confirmar total de páginas, metadatos y marcadores (*bookmarks*).
   - Renderizar páginas críticas (portada, índices, tablas largas, figuras clave) a 150 DPI con `render_preview` / `pdfcraft-cli render` para detectar saltos huérfanos, desbordamientos o cortes de leyendas antes de entregar.

> **Extensibilidad por proyecto:** Si un proyecto concreto ya cuenta con scripts propios de compilación en su carpeta `tools/`, respetar su secuencia invocándolos desde sus rutas sin modificar su código base salvo solicitud explícita.
