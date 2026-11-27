# Flujo Universal de Redacción Académica y Auditoría Documental

Esta referencia define los **dos modos de redacción** de `academic-writer-hub` para cualquier manuscrito académico (tesis, capítulo, informe técnico o artículo científico) a partir de los archivos base y normas que proporcione el usuario.

---

## Entradas Configurables del Proyecto

Antes de ejecutar cualquier etapa, identifica o solicita las entradas del proyecto actual:

- **Manuscrito base o notas crudas:** `<manuscrito_base.docx>` (o `.md` / `.tex`) y/o `<carpeta_datos_y_notas>/` (tablas CSV/Excel, logs experimentales, borradores).
- **Normativa o manual institucional (opcional):** `<normativa.pdf>` o `<normativa.md>` (reglamento de tesis, guía de autores, manual APA/IEEE/ACS/Vancouver).
- **Plantilla o documento modelo de estilo (opcional):** `<plantilla_estilos.docx>` o `<corpus_referencia.docx>`.
- **Estilo de citación (opcional):** archivo `<estilo.csl>` o norma explícita (APA 7, IEEE, ACS, Vancouver, Harvard).

---

## Modo 1 — Modo Quirúrgico (Por Defecto: Tareas Puntuales y Capítulos Existentes)

Usar para redactar/editar un capítulo o sección específica, mejorar estilo o auditar cumplimiento normativo sobre un documento existente.

### Etapa 1 — Borrador inicial y estructuración (`NeuroWriter` o redacción estructurada)

- **Herramienta opcional:** `NeuroWriter` (`<NEUROWRITER_DIR>/generate.py`, si existe un modelo `.h5` entrenado para el dominio del proyecto):
  ```powershell
  & "<NEUROWRITER_PYTHON>" "<NEUROWRITER_DIR>\generate.py" `
    "<modelo.h5>" "<encoder.enc>" --seed "<texto_inicial>" --creativity 0.5 --maxtokens 200
  ```
- **Alternativa estándar (sin modelo entrenado):** Redactar directamente el borrador técnico respetando el registro académico del idioma del manuscrito (precisión terminológica, voz pasiva refleja o impersonal en metodología, cohesión argumentativa en discusión y conclusiones).

### Etapa 2 — Evaluación y calibración de estilo académico (`TinyStyler`)

- **Herramienta opcional:** `TinyStyler` / embeddings de estilo (`AnnaWegmann/Style-Embedding`, 768-dim) calibrados sobre el `<corpus_referencia.docx>` del usuario o de su institución/revista.
- **Flujo de trabajo:**
  1. Extraer oraciones limpias del `<corpus_referencia.docx>` por sección (`introduccion`, `metodologia`, `resultados`, `conclusiones`, `master`) y calcular sus centroides si aún no existen.
  2. Evaluar los párrafos redactados comparando su similitud de coseno contra el centroide de la sección objetivo.
- **Criterios de calidad estilométrica:**
  - **Similitud de estilo objetivo:** ≥ 80 % frente al perfil del corpus de referencia (cuando exista).
  - **Longitud de oración equilibrada:** Evitar oraciones > 45 palabras sin puntuación clara o < 10 palabras sin articulación.
  - **Consistencia de tiempo y voz:** Pasado impersonal/pasiva refleja en metodología; presente para hechos establecidos y pasado para resultados propios en discusión.
  - **Integridad científica:** Nunca inventar datos, referencias ni resultados experimentales.

### Etapa 3 — Auditoría final de formato y cumplimiento normativo (`StyleGuard`)

- **Herramienta:** `StyleGuard` (`<STYLEGUARD_DIR>/cli.py`) o inspección estructural con `python-docx`.
- **Extraer reglas desde cualquier manual (si no existe preset):**
  ```powershell
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    extract "<normativa.pdf>" --save-as "<nombre_institucion_o_revista>"
  ```
- **Auditar estructura y simular/aplicar formato sobre copia:**
  ```powershell
  # 1. Auditoría estructural
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    structure "<manuscrito_base.docx>" --rules-id "<rules_id>"

  # 2. Simulación sin escritura (--dry-run)
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    format --input "<manuscrito_base.docx>" --rules-id "<rules_id>" --dry-run

  # 3. Aplicar formateo en archivo de salida (sin sobrescribir el original)
  & "<STYLEGUARD_PYTHON>" "<STYLEGUARD_DIR>\cli.py" `
    format --input "<manuscrito_base.docx>" --rules-id "<rules_id>" --out "<manuscrito_auditado.docx>"
  ```
- **Nota sobre índices:** Para regenerar Tabla de Contenido, Lista de Tablas y Lista de Figuras con paginación real en Word, continuar con [pipeline.md](pipeline.md).

---

## Modo 2 — Modo PaperOrchestra (Multi-Agente *End-to-End* desde Datos Crudos)

Activar **únicamente** cuando el usuario elija este modo en la pregunta inicial (p. ej., redactar un artículo científico completo desde notas/tablas crudas o condensar una tesis en un paper publicable).

### Variante A — Orquestación Nativa en Antigravity (Español o Inglés; Word `.docx` o LaTeX `.tex`)

Implementa el pipeline de **5 roles especializados** inspirado en **Google PaperOrchestra** usando las skills ya instaladas, manteniendo trazabilidad científica y evitando prosa genérica:

| Rol / Etapa | Responsabilidad | Skill / Herramienta Asignada | Entregable de la Etapa |
| :--- | :--- | :--- | :--- |
| **1. Outline Agent** | Ingerir notas, logs, tablas y objetivos; construir el grafo de argumentos, estructura de secciones y lista planificada de figuras/tablas. | Orquestador (`academic-writer-hub`) | Plan estructurado (`outline.md` / JSON) aprobado por el usuario antes de redactar. |
| **2. Literature Review Agent** | Buscar, filtrar y verificar referencias reales sin alucinaciones para antecedentes, estado del arte y comparación de resultados. | `academic-paper-toolkit` (+ plugins de literatura científica si aplican) | Tabla de fuentes verificadas con DOI + archivo `.bib` o citas normalizadas. |
| **3. Plotting Agent** | Generar gráficos cuantitativos publicables y esquemas metodológicos coordinados con la numeración del *Outline*. | `scientific-plotting` + `mermaid-diagrams` (ver [figures.md](figures.md)) | Figuras vectoriales (`.pdf`/`.svg`) + `.png` ≥ 300 DPI con pies de figura consistentes. |
| **4. Section Writing Agent** | Redactar cada sección integrando tablas, ecuaciones, citas verificadas y referencias cruzadas a las figuras generadas. | `latex-paper-assistant` (si LaTeX) o `NeuroWriter`/redacción estructurada + `python-docx` (si Word) | Borrador completo del manuscrito (`.tex` o `.docx`). |
| **5. Content Refinement Agent** | Ejecutar un ciclo iterativo de crítica tipo *peer-review* (vacíos lógicos, afirmaciones sin respaldo, claridad, consistencia de cifras) y calibrar estilo y formato final. | Revisión crítica iterativa → `TinyStyler` (estilo) → `StyleGuard` (formato Word) o compilación/linting LaTeX | Manuscrito refinado listo para [pipeline.md](pipeline.md). |

> **Regla de control humano:** Detenerse tras el **Paso 1 (*Outline*)** para confirmar estructura y alcance con el usuario antes de lanzar la redacción completa. En el **Paso 5**, conservar solo revisiones que mejoren claridad o rigor sin alterar datos experimentales.

### Variante B — Repositorio Oficial (`google-research/paper-orchestra`, Opcional)

Si el usuario dispone del repositorio oficial clonado en `<PAPER_ORCHESTRA_DIR>` y busca un borrador automático en **LaTeX e inglés** para plantilla de conferencia/revista (CVPR, ICLR, IEEE, etc.):
1. Verificar `<PAPER_ORCHESTRA_DIR>`, el entorno Python configurado y las credenciales de API/búsqueda requeridas.
2. Preparar los insumos crudos (notas, tablas de resultados y plantilla `.tex`) en la carpeta de entrada del proyecto.
3. Ejecutar el pipeline oficial y pasar el manuscrito resultante por `latex-paper-assistant` (validación de `.bib` y compilación) y `scientific-plotting` (verificación de calidad de figuras) antes de entregar.

---

## Enrutamiento Complementario de Escritura

- **Bibliografía, DOIs, citas y Zotero:** Delegar a `academic-paper-toolkit`.
- **Manuscrito o paper en LaTeX (IEEE, Elsevier, Springer, ACM, arXiv):** Delegar a `latex-paper-assistant` (`booktabs`, `siunitx`, `cleveref` y validación de `.bib`).
- **Inspección o edición de PDFs de fuentes/borradores:** Delegar a `pdfcraft`; si el PDF es un escaneo borroso o con sombras, restaurarlo primero con `document-enhancer`.
