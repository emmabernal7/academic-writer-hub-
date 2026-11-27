# Flujo Universal de Redacción Académica y Auditoría Documental

Esta referencia define el flujo estándar y reutilizable para **redactar, estilizar y auditar** cualquier manuscrito académico (tesis, capítulo, informe técnico o artículo científico) a partir de los archivos base y normas que proporcione el usuario.

---

## Entradas Configurables del Proyecto

Antes de ejecutar cualquier etapa, identifica las entradas suministradas por el usuario (o solicita las que falten):

- **Manuscrito o capítulo base:** `<manuscrito_base.docx>` (o `.md` / `.tex`).
- **Normativa o manual institucional (opcional):** `<normativa.pdf>` o `<normativa.md>` (reglamento de tesis, guía de autores de revista, manual APA/IEEE/ACS/Vancouver).
- **Plantilla o documento modelo de estilo (opcional):** `<plantilla_estilos.docx>` o `<corpus_referencia.docx>`.
- **Estilo de citación (opcional):** archivo `<estilo.csl>` o norma explícita (APA 7, IEEE, ACS, Vancouver, Harvard).

---

## Flujo en 3 Etapas: Borrador → Transferencia de Estilo → Auditoría Normativa

### Etapa 1 — Borrador inicial y estructuración (`NeuroWriter` o redacción estructurada)

- **Herramienta opcional:** `NeuroWriter` (`<NEUROWRITER_DIR>/generate.py`, si el entorno cuenta con un modelo `.h5` entrenado para el dominio del proyecto).
- **Cuándo usar `NeuroWriter`:** Para explorar continuaciones o borradores fluidos a partir de una semilla estilística entrenada en el corpus del usuario:
  ```powershell
  & "<NEUROWRITER_PYTHON>" "<NEUROWRITER_DIR>\generate.py" `
    "<modelo.h5>" "<encoder.enc>" --seed "<texto_inicial>" --creativity 0.5 --maxtokens 200
  ```
- **Alternativa estándar (sin modelo entrenado):** Redactar directamente el borrador técnico respetando el registro académico del idioma del manuscrito (precisión terminológica, voz pasiva refleja o impersonal en metodología, cohesión argumentativa en discusión y conclusiones).

---

### Etapa 2 — Evaluación y calibración de estilo académico (`TinyStyler`)

- **Herramienta opcional:** `TinyStyler` / embeddings de estilo (`AnnaWegmann/Style-Embedding`, 768-dim) calibrados sobre el `<corpus_referencia.docx>` del usuario o de su institución/revista.
- **Cuándo usarlo:** Cuando el usuario dispone de uno o más manuscritos de referencia y desea asegurar consistencia de tono y estilo entre capítulos o autores.
- **Flujo de trabajo:**
  1. Si el proyecto aún no tiene embeddings de estilo, extraer oraciones limpias del `<corpus_referencia.docx>` por sección (`introduccion`, `metodologia`, `resultados`, `conclusiones`, `master`) y calcular sus centroides.
  2. Evaluar los párrafos redactados comparando su similitud de coseno contra el centroide de la sección objetivo.
- **Criterios de calidad estilométrica:**
  - **Similitud de estilo objetivo:** ≥ 80 % frente al perfil del corpus de referencia (cuando exista).
  - **Longitud de oración equilibrada:** Evitar oraciones excesivamente largas (> 45 palabras sin puntuación clara) o fragmentos telegráficos (< 10 palabras sin articulación).
  - **Consistencia de tiempo y voz:** Pasado impersonal/pasiva refleja en metodología; presente para hechos establecidos y pasado para resultados propios en discusión.
  - **Integridad científica:** Nunca inventar datos, referencias ni resultados experimentales.

---

### Etapa 3 — Auditoría final de formato y cumplimiento normativo (`StyleGuard`)

- **Herramienta:** `StyleGuard` (`<STYLEGUARD_DIR>/cli.py`) o inspección estructural directa con `python-docx`.
- **Paso 3.1 — Extraer reglas desde cualquier manual (si aún no existe un preset para la institución/revista):**
  ```powershell
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    extract "<normativa.pdf>" --save-as "<nombre_institucion_o_revista>"
  ```
- **Paso 3.2 — Auditar la estructura del manuscrito sin modificar el original:**
  ```powershell
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    structure "<manuscrito_base.docx>" --rules-id "<rules_id>"
  ```
- **Paso 3.3 — Simular y aplicar formateo sobre una copia de salida:**
  ```powershell
  # Simulación sin escritura
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    format --input "<manuscrito_base.docx>" --rules-id "<rules_id>" --dry-run

  # Aplicar cambios guardando en un archivo nuevo (nunca sobrescribir el original sin respaldo)
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    format --input "<manuscrito_base.docx>" --rules-id "<rules_id>" --out "<manuscrito_auditado.docx>"
  ```
- **Nota sobre índices y tablas de contenido:** Para regenerar la Tabla de Contenido, Lista de Tablas y Lista de Figuras con paginación real en Word, continuar con [pipeline.md](pipeline.md).

---

## Enrutamiento Complementario de Escritura

- **Bibliografía, DOIs, citas y Zotero:** Delegar a `academic-paper-toolkit`.
- **Manuscrito o paper en LaTeX (IEEE, Elsevier, Springer, ACM, arXiv):** Delegar a `latex-paper-assistant` (`booktabs`, `siunitx`, `cleveref` y validación de `.bib`).
- **Inspección o edición de PDFs de fuentes/borradores:** Delegar a `pdfcraft`; si el PDF es un escaneo borroso o con sombras, restaurarlo primero con `document-enhancer`.
