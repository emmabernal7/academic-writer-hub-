---
name: revealjs-slides
description: Create interactive HTML scientific and technical presentations using Reveal.js (hakimel/reveal.js) with KaTeX/MathJax equations, code highlighting, fragments, speaker notes, auto-animate, 2D vertical/horizontal slide navigation, and scrollable wide data tables. Use when the user asks for an interactive web presentation, Reveal.js deck, HTML academic defense, or browser-based slides with LaTeX math.
---

# Reveal.js Interactive Scientific & Technical Presentations

Build self-contained or offline-ready interactive HTML presentations powered by [hakimel/reveal.js](https://github.com/hakimel/reveal.js).

## Local Offline Assets vs CDN

Offline assets from `hakimel/reveal.js` are bundled in this skill at:
- `assets/revealjs/dist/` (`reveal.js`, `reveal.css`, `reset.css`, and `theme/*.css`: `white.css`, `black.css`, `serif.css`, `simple.css`, `sky.css`, `night.css`, `moon.css`, `dracula.css`, `solarized.css`, `league.css`, `beige.css`, `blood.css`)
- `assets/revealjs/plugin/` (`math`, `markdown`, `highlight`, `notes`, `zoom`, `search`)

Choose the delivery mode based on user needs:
1. **CDN Single-File Mode** (great for portable single `.html` file with internet access): load `reveal.js@5` + `KaTeX` / `MathJax` from `unpkg` or `jsdelivr`, and embed local figures as Base64 data URIs (`data:image/png;base64,...`) so a single `.html` file can be shared anywhere.
2. **Offline Folder Mode** (zero internet needed): copy `assets/revealjs/dist` and `assets/revealjs/plugin` into the presentation folder alongside `index.html` and `figures/`.

## Recommended Boilerplate (Academic / Scientific 16:9 Deck)

```html
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Presentación Científica</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5/dist/reset.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5/dist/reveal.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5/dist/theme/white.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5/plugin/highlight/monokai.css">
  <style>
    :root {
      --r-main-font-size: 26px;
      --r-heading-color: #1e293b;
      --r-link-color: #0284c7;
    }
    .reveal .slides section { text-align: left; }
    .reveal h1, .reveal h2, .reveal h3 { text-transform: none; font-weight: 700; }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; align-items: center; }
    .table-scroll { overflow-x: auto; max-height: 460px; overflow-y: auto; border: 1px solid #cbd5e1; border-radius: 8px; }
    .table-scroll table { font-size: 0.68em; width: 100%; border-collapse: collapse; }
    .table-scroll th { position: sticky; top: 0; background: #0f172a; color: #fff; }
    figure figcaption { font-size: 0.65em; color: #475569; margin-top: 0.4rem; text-align: center; }
  </style>
</head>
<body>
  <div class="reveal">
    <div class="slides">
      <!-- Portada -->
      <section style="text-align: center;">
        <h2>Título del Estudio Científico</h2>
        <p>Autor · Institución / Universidad</p>
        <aside class="notes">Notas del orador para la portada.</aside>
      </section>

      <!-- Diapositiva 2 columnas con ecuación LaTeX y Figura numerada -->
      <section data-auto-animate>
        <h3>1. Fundamento Físico-Químico</h3>
        <div class="grid-2">
          <div>
            <ul>
              <li class="fragment">Cinética de hinchamiento e difusión:</li>
            </ul>
            <p>$$\frac{M_t}{M_\infty} = k \cdot t^n$$</p>
          </div>
          <figure>
            <img src="figures/fig1.png" alt="Figura 1" style="max-height: 380px;">
            <figcaption><strong>Figura 1.</strong> Descripción formal de la figura.</figcaption>
          </figure>
        </div>
      </section>
    </div>
  </div>

  <script src="https://cdn.jsdelivr.net/npm/reveal.js@5/dist/reveal.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@5/plugin/math/math.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@5/plugin/notes/notes.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@5/plugin/highlight/highlight.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/reveal.js@5/plugin/zoom/zoom.js"></script>
  <script>
    Reveal.initialize({
      width: 1280,
      height: 720,
      margin: 0.06,
      hash: true,
      slideNumber: 'c/t',
      plugins: [ RevealMath.KaTeX, RevealNotes, RevealHighlight, RevealZoom ]
    });
  </script>
</body>
</html>
```

## Key Scientific Presentation Guidelines
- **2D Navigation**: Nest `<section>` inside `<section>` to put main talk slides horizontally and supplementary appendices (`S1`, `S2`...) vertically below relevant results slides!
- **Interactive Zoom**: Hold `Alt` + click (via `RevealZoom`) to zoom into dense XRD diffractograms, FTIR spectra, or molecular docking poses during Q&A.
- **Speaker View**: Press `S` in the browser to open Presenter Console with timer, next slide preview, and `<aside class="notes">`.
- **PDF Export**: Append `?print-pdf` to the URL and print from Chrome/Edge (`Save as PDF`, Landscape, Margins: None, Background graphics: On).
