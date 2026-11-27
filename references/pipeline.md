# Pipeline Universal de Compilación Word (`.docx`) y Exportación PDF

Esta referencia define el flujo reproducible para ensamblar, estilizar, indexar y exportar **cualquier manuscrito o tesis en Microsoft Word (`.docx`)** a partir de los archivos base entregados por el usuario, sin depender de rutas ni nombres fijos.

---

## Entradas del Usuario

Identificar al inicio de la ejecución:
- **Archivo base o capítulos fuente:** `<manuscrito_base.docx>` o carpeta `<carpeta_capitulos>/` (`*.docx`).
- **Plantilla de estilos Word (opcional):** `<plantilla_estilos.docx>` (cualquier `.docx` institucional o de referencia cuyos estilos se deseen heredar).
- **Manual o preset de reglas (opcional):** `<normativa.pdf|.md>` o `<rules_id>` para auditoría con `StyleGuard`.
- **Carpeta de salida:** `<directorio_salida>/` (manteniendo siempre intacto el archivo original o creando una copia `*_backup.docx`).

---

## Prerrequisitos del Entorno

- **Python 3.10+** con `python-docx` (y `pywin32` en Windows si se automatiza Microsoft Word para repaginación, campos e índices).
- **Motor de maquetación y exportación PDF:** Microsoft Word (`win32com.client`) en Windows, o LibreOffice (`soffice --headless --convert-to pdf`) en entornos sin Word.
- **Archivos cerrados:** Cerrar `<manuscrito_base.docx>` y su PDF destino antes de ejecutar scripts de escritura para evitar bloqueos (`PermissionError` / `COM Error`).

---

## Secuencia Universal en 4 Etapas

### Etapa 1 — Ensamblaje y limpieza estructural (`.docx`)
- **Objetivo:** Integrar preliminares (portada, resumen, dedicatoria/agradecimientos), capítulos, tablas, figuras y bibliografía en un único `<manuscrito_maestro.docx>` (o trabajar directamente sobre una copia del `<manuscrito_base.docx>` cuando ya es un documento único).
- **Reglas técnicas (`python-docx`):**
  - Preservar saltos de sección (`w:sectPr`) para separar numeración romana en páginas preliminares y arábiga desde la Introducción.
  - Verificar que los encabezados usen estilos jerárquicos reales (`Heading 1` / `Título 1` hasta `Heading 3` / `Título 3`), nunca texto normal en negrita simulando títulos.
  - Verificar que las figuras y tablas lleven títulos consistentes (`Figura N.` / `Tabla N.`) para su indexación automática.

### Etapa 2 — Transferencia y unificación de estilos Word
- **Objetivo:** Sincronizar la hoja de estilos desde `<plantilla_estilos.docx>` hacia `<manuscrito_maestro.docx>` (o aplicar el conjunto de reglas de `StyleGuard`).
- **Qué transferir:** Estilos de párrafo principales (`Normal`, `Heading 1`–`4`, `Figura`, `Tabla`, `TDC 1`–`3`, citas/referencias), prioridades de galería rápida (*QuickStyles*) y configuración de página (tamaño Carta/A4 y márgenes exigidos por `<normativa>`).
- **Alternativa con `StyleGuard`:**
  ```powershell
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    format --input "<manuscrito_maestro.docx>" --rules-id "<rules_id>" --out "<manuscrito_estilizado.docx>"
  ```

### Etapa 3 — Repaginación e índices automáticos (TDC, Tablas y Figuras)
- **Objetivo:** Garantizar que la **Tabla de Contenido**, la **Lista de Tablas** y la **Lista de Figuras** reflejen los números de página reales del documento final.
- **Procedimiento recomendado (Word COM vía `pywin32`):**
  1. Abrir `<manuscrito_maestro.docx>` en `Word.Application` (`Visible = False`).
  2. Ejecutar `doc.Repaginate()` y `doc.Fields.Update()` (y `toc.Update()` para cada elemento en `doc.TablesOfContents` / `doc.TablesOfFigures`).
  3. Si el documento usa índices generados programáticamente, extraer el número de página real de cada encabezado, `Figura` y `Tabla` mediante `p.Range.Information(3)` (`wdActiveEndPageNumber`) tras repaginar.
  4. Guardar y cerrar limpiamente el documento y la instancia de Word (`word.Quit()`).

### Etapa 4 — Exportación a PDF final con marcadores de navegación
- **Objetivo:** Generar `<manuscrito_maestro.pdf>` optimizado para impresión y navegación digital.
- **Con Microsoft Word (`win32com.client`):**
  - Llamar a `doc.ExportAsFixedFormat(...)` con:
    - `ExportFormat = 17` (`wdExportFormatPDF`)
    - `OptimizeFor = 0` (`wdExportOptimizeForPrint`)
    - `CreateBookmarks = 1` (`wdExportCreateHeadingBookmarks`, crea el índice lateral de marcadores a partir de los títulos)
    - `DocStructureTags = True` y `IncludeDocProps = True`
- **Con LibreOffice (alternativa multiplataforma):**
  ```powershell
  soffice --headless --convert-to pdf --outdir "<directorio_salida>" "<manuscrito_maestro.docx>"
  ```

---

## Auditoría Post-Compilación (Verificación Obligatoria)

1. **Verificación normativa sobre el `.docx` (`StyleGuard`, si existe normativa cargada):**
   ```powershell
   & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
     structure "<manuscrito_maestro.docx>" --rules-id "<rules_id>"
   ```
2. **Inspección visual y estructural sobre el `.pdf` (`pdfcraft`):**
   - Ejecutar `doc_info` / `pdfcraft-cli info "<manuscrito_maestro.pdf>"` para confirmar total de páginas, metadatos y presencia de marcadores (*bookmarks*).
   - Renderizar páginas críticas (portada, índices, tablas largas, figuras clave) a 150 DPI con `render_preview` / `pdfcraft-cli render` para detectar saltos huérfanos, desbordamientos o cortes de leyendas antes de entregar.

> **Extensibilidad por proyecto:** Si un proyecto concreto ya cuenta con scripts propios de compilación Word/PDF en su carpeta `tools/`, respetar su secuencia (ensamblaje → estilos → índices → PDF) invocándolos desde sus rutas sin modificar su código base salvo solicitud explícita.
