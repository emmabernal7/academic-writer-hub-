---
name: academic-paper-toolkit
description: Academic research assistant for searching papers and researcher profiles, retrieving metadata, tracking citations, downloading scientific PDFs, and syncing with Zotero using Crossref REST API, Unpaywall, Semantic Scholar, Sci-Hub Fast CDN, Google Scholar (scholarly + OpenAlex), ORCID Public API v3.0, Scopus, PyPaperBot, and Pyzotero. Use whenever the user asks to search for papers or researcher profiles, fetch citations, get metadata by DOI, download article PDFs, or manage Zotero references.
---

# Academic Paper Toolkit (v2.2 Global)

Comprehensive workflow for discovering scientific literature, profiling researchers across Google Scholar, ORCID, and Scopus, retrieving Crossref metadata and citation networks, downloading article PDFs via cascaded Open Access + Sci-Hub Fast CDN, and managing references with Zotero.

## Supported Tools & APIs

1. **Crossref REST API** — Official metadata, citation counts (`is-referenced-by-count`), and bibliographic references by DOI.
2. **Multi-Engine PDF Downloader** — Cascaded resolver: Unpaywall → Semantic Scholar OA → Preprints (arXiv/bioRxiv) → Publisher Direct (Highwire) → Europe PMC → Sci-Hub Fast CDN (`sci.bban.top`) & active mirrors (`.ren`, `.wf`) → Anna's Archive (SciDB).
3. **Google Scholar (`scholarly` + Direct Profile + OpenAlex)** — Article search and login-free researcher profile lookup ($h$-index, $i10$-index, citations, affiliations).
4. **ORCID Public API v3.0** — Free, key-less researcher search, affiliations, and verified works catalog with DOIs.
5. **Scopus Author Search** — Elsevier Developer API (with optional `SCOPUS_API_KEY`) + Open Scopus Registry fallback.
6. **Pyzotero (`pyzotero`)** — Full read/write Zotero Web API v3 integration.
7. **PyPaperBot** — Batch CLI downloader fallback.

---

## Quick Usage via Helper Script

Script path: `%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py`

```bash
# 1. Get Article Metadata by DOI
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" meta 10.1038/nature12373

# 2. Get Citations & References
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" citations 10.1038/nature12373

# 3. Search Papers (Crossref or Google Scholar)
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" search "quantum computing" --rows 5
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" scholar-search "attention is all you need" --limit 5

# 4. Download Paper PDF (Open Access + Sci-Hub Fast CDN cascade)
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" download 10.1016/j.surfin.2021.101124 --dir papers/

# 5. Search Researcher Profiles (Google Scholar, ORCID v3.0, Scopus)
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" author "Geoffrey Hinton"
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" orcid "Yoshua Bengio"
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" orcid 0000-0002-9322-3515 --works
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" scopus "Geoffrey Hinton"

# 6. Zotero Integration
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" zotero-list --library-id <ID> --api-key <KEY>
python "%USERPROFILE%\.gemini\config\skills\academic-paper-toolkit\scripts\paper_tools.py" zotero-add <DOI> --library-id <ID> --api-key <KEY>
```

---

## Associated Local Web Applications
* **Companion Web UIs (optional):** Academic Paper Studio (Port `8765`) and Independent Academic Search (Port `8766`), if installed locally.
