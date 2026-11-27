#!/usr/bin/env python3
"""
Academic Paper Toolkit v2.2 (Global Skill)
Unified helper script for:
- Crossref REST API (metadata, citations, references)
- Multi-engine Open Access & Sci-Hub Fast CDN PDF download (Unpaywall, Semantic Scholar, Highwire, Europe PMC, Preprints, sci.bban.top, Anna's Archive)
- Google Scholar (articles + login-free author profile resolver with OpenAlex fallback)
- ORCID Public API v3.0 (researcher profiles & works with DOIs)
- Scopus Author Search (Elsevier official API + Open Registry fallback)
- PyPaperBot & Pyzotero integration
"""

import sys
import os
import json
import argparse
import requests
import re
import urllib.parse
from bs4 import BeautifulSoup

BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

# --- 1. CROSSREF API ---
def crossref_get_work(doi, mailto="academic.studio@local"):
    headers = {"User-Agent": f"AcademicStudio/2.2 (mailto:{mailto})"}
    url = f"https://api.crossref.org/works/{doi}"
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    message = resp.json().get("message", {})

    return {
        "doi": message.get("DOI"),
        "title": message.get("title", [""])[0] if message.get("title") else "",
        "authors": [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in message.get("author", [])],
        "container_title": message.get("container-title", [""])[0] if message.get("container-title") else "",
        "publisher": message.get("publisher"),
        "published_year": message.get("published-print", {}).get("date-parts", [[None]])[0][0] or message.get("published-online", {}).get("date-parts", [[None]])[0][0],
        "is_referenced_by_count": message.get("is-referenced-by-count", 0),
        "references_count": message.get("references-count", 0),
        "URL": message.get("URL"),
        "abstract": message.get("abstract", "")
    }

def crossref_get_citations(doi, mailto="academic.studio@local"):
    headers = {"User-Agent": f"AcademicStudio/2.2 (mailto:{mailto})"}
    url = f"https://api.crossref.org/works/{doi}"
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    message = resp.json().get("message", {})
    return {
        "doi": message.get("DOI"),
        "title": message.get("title", [""])[0] if message.get("title") else "",
        "citation_count": message.get("is-referenced-by-count", 0),
        "references": message.get("reference", [])
    }

def crossref_search(query, rows=5, mailto="academic.studio@local"):
    headers = {"User-Agent": f"AcademicStudio/2.2 (mailto:{mailto})"}
    url = "https://api.crossref.org/works"
    params = {"query": query, "rows": rows}
    resp = requests.get(url, headers=headers, params=params, timeout=15)
    resp.raise_for_status()
    items = resp.json().get("message", {}).get("items", [])
    return [{
        "doi": item.get("DOI"),
        "title": item.get("title", [""])[0] if item.get("title") else "",
        "journal": item.get("container-title", [""])[0] if item.get("container-title") else "",
        "year": item.get("published", {}).get("date-parts", [[None]])[0][0],
        "citations": item.get("is-referenced-by-count", 0)
    } for item in items]

# --- 2. MULTI-ENGINE OPEN ACCESS & SCI-HUB FAST CDN RESOLVER ---
SCI_HUB_MIRRORS = [
    "https://sci-hub.ren",
    "https://sci-hub.wf",
    "https://sci-hub.ru",
    "https://sci-hub.st"
]

def download_pdf_from_url(url, output_path, headers=None, timeout=20):
    req_headers = dict(BROWSER_HEADERS)
    if headers:
        req_headers.update(headers)
    try:
        r = requests.get(url, headers=req_headers, timeout=timeout, allow_redirects=True)
        if r.status_code == 200 and len(r.content) > 1500:
            ct = r.headers.get("Content-Type", "").lower()
            if b"%PDF" in r.content[:1024] or "application/pdf" in ct:
                with open(output_path, "wb") as f:
                    f.write(r.content)
                return True
    except Exception:
        pass
    return False

def download_paper_cascaded(doi, output_dir="downloads", filename=None):
    """
    Cascaded resolver:
    1. Unpaywall API
    2. Semantic Scholar Open Access API
    3. Publisher Landing Page (Highwire citation_pdf_url)
    4. Europe PMC & Preprints (arXiv / bioRxiv)
    5. Sci-Hub Fast CDN (sci.bban.top) & active mirrors (.ren, .wf)
    6. Anna's Archive (SciDB / Z-Lib / LibGen)
    """
    os.makedirs(output_dir, exist_ok=True)
    cleaned_id = doi.strip()
    m = re.search(r'10\.\d{4,9}/[-._;()/:A-Za-z0-9]+', cleaned_id)
    if m:
        cleaned_id = m.group(0)

    if not filename:
        safe_doi = re.sub(r'[^a-zA-Z0-9_\-.]', '_', cleaned_id)
        filename = f"{safe_doi}.pdf"
    output_path = os.path.join(output_dir, filename)

    # 1. Unpaywall API
    try:
        r = requests.get(f"https://api.unpaywall.org/v2/{cleaned_id}?email=academic.studio@local", timeout=10)
        if r.status_code == 200:
            data = r.json()
            if data.get("is_oa"):
                best = data.get("best_oa_location") or {}
                if best.get("url_for_pdf") and download_pdf_from_url(best["url_for_pdf"], output_path):
                    return {"success": True, "source": "Open Access (Unpaywall)", "path": os.path.abspath(output_path)}
                for loc in data.get("oa_locations", []):
                    if loc.get("url_for_pdf") and download_pdf_from_url(loc["url_for_pdf"], output_path):
                        return {"success": True, "source": "Open Access (Unpaywall Repo)", "path": os.path.abspath(output_path)}
    except Exception:
        pass

    # 2. Semantic Scholar Open Access API
    try:
        r = requests.get(f"https://api.semanticscholar.org/graph/v1/paper/{cleaned_id}?fields=openAccessPdf", timeout=8)
        if r.status_code == 200:
            pdf_url = (r.json().get("openAccessPdf") or {}).get("url")
            if pdf_url and download_pdf_from_url(pdf_url, output_path):
                return {"success": True, "source": "Open Access (Semantic Scholar)", "path": os.path.abspath(output_path)}
    except Exception:
        pass

    # 3. Preprints (arXiv / bioRxiv)
    if "arxiv" in cleaned_id.lower() or "10.48550" in cleaned_id:
        am = re.search(r'arXiv\.([0-9]+\.[0-9]+)', cleaned_id, re.IGNORECASE) or re.search(r'([0-9]{4}\.[0-9]{4,5})', cleaned_id)
        if am and download_pdf_from_url(f"https://arxiv.org/pdf/{am.group(1)}.pdf", output_path):
            return {"success": True, "source": f"Preprint (arXiv:{am.group(1)})", "path": os.path.abspath(output_path)}
    if cleaned_id.startswith("10.1101/"):
        if download_pdf_from_url(f"https://www.biorxiv.org/content/{cleaned_id}.full.pdf", output_path):
            return {"success": True, "source": "Preprint (bioRxiv/medRxiv)", "path": os.path.abspath(output_path)}

    # 4. Publisher Landing Page (Highwire meta tag)
    try:
        r = requests.get(f"https://doi.org/{cleaned_id}", headers=BROWSER_HEADERS, timeout=12, allow_redirects=True)
        if r.status_code == 200:
            soup = BeautifulSoup(r.text, "html.parser")
            meta_pdf = soup.find("meta", {"name": "citation_pdf_url"})
            if meta_pdf and meta_pdf.get("content"):
                if download_pdf_from_url(meta_pdf["content"], output_path):
                    return {"success": True, "source": "Open Access (Publisher Direct)", "path": os.path.abspath(output_path)}
    except Exception:
        pass

    # 5. Europe PMC
    try:
        r = requests.get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:{cleaned_id}&format=json", timeout=10)
        if r.status_code == 200:
            results = r.json().get("resultList", {}).get("result", [])
            if results and results[0].get("pmcid"):
                pmc_url = f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={results[0]['pmcid']}&blobtype=pdf"
                if download_pdf_from_url(pmc_url, output_path):
                    return {"success": True, "source": f"Open Access (Europe PMC: {results[0]['pmcid']})", "path": os.path.abspath(output_path)}
    except Exception:
        pass

    # 6. Sci-Hub Fast CDN (sci.bban.top)
    for direct_url in [f"https://sci.bban.top/pdf/{cleaned_id}.pdf", f"https://sci.bban.top/pdf/{cleaned_id}"]:
        if download_pdf_from_url(direct_url, output_path, timeout=15):
            return {"success": True, "source": "Sci-Hub (Fast CDN: sci.bban.top)", "path": os.path.abspath(output_path)}

    # 7. Sci-Hub Multi-Mirror (skipping ALTCHA / DDoS-Guard)
    for mirror in SCI_HUB_MIRRORS:
        try:
            r = requests.get(f"{mirror}/{cleaned_id}", headers=BROWSER_HEADERS, timeout=10)
            if r.status_code != 200 or "altcha" in r.text.lower() or "ddos-guard" in r.text.lower():
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            pdf_url = None
            for tag_name in ["embed", "iframe", "object"]:
                el = soup.find(tag_name, id="pdf") or soup.find(tag_name, type="application/pdf") or soup.find(tag_name)
                if el:
                    src = el.get("src") or el.get("data")
                    if src and any(k in src.lower() for k in [".pdf", "bban.top", "sci", "download"]):
                        pdf_url = src
                        break
            if not pdf_url:
                btn = soup.find("button", onclick=True)
                if btn:
                    bm = re.search(r'location\.href\s*=\s*[\x27\x22]([^\x27\x22]+)[\x27\x22]', btn['onclick'])
                    if bm:
                        pdf_url = bm.group(1)
            if pdf_url:
                pdf_url = pdf_url.split("#")[0]
                if pdf_url.startswith("//"):
                    pdf_url = "https:" + pdf_url
                elif pdf_url.startswith("/"):
                    pdf_url = mirror + pdf_url
                if download_pdf_from_url(pdf_url, output_path):
                    return {"success": True, "source": f"Sci-Hub ({mirror})", "path": os.path.abspath(output_path)}
        except Exception:
            continue

    # 8. Anna's Archive (SciDB)
    for aa_mirror in ["https://annas-archive.org", "https://annas-archive.se", "https://annas-archive.li"]:
        try:
            r_scidb = requests.get(f"{aa_mirror}/scidb/{cleaned_id}", headers=BROWSER_HEADERS, timeout=12)
            if r_scidb.status_code == 200 and b"%PDF" in r_scidb.content[:1024]:
                with open(output_path, "wb") as f:
                    f.write(r_scidb.content)
                return {"success": True, "source": "Anna's Archive (SciDB)", "path": os.path.abspath(output_path)}
        except Exception:
            continue

    return {"success": False, "error": f"Could not find or download PDF for {doi}"}

# --- 3. PYPAPERBOT RUNNER ---
def run_pypaperbot_doi(doi, dwn_dir="downloads", mirror="https://sci-hub.ren"):
    import subprocess
    cmd = [sys.executable, "-m", "PyPaperBot", "--doi", doi, "--dwn-dir", dwn_dir, "--scihub-mirror", mirror]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return {"returncode": res.returncode, "stdout": res.stdout, "stderr": res.stderr}

# --- 4. GOOGLE SCHOLAR (RESILIENT LOGIN-FREE AUTHOR & ARTICLE SEARCH) ---
def _fetch_direct_scholar_profile(scholar_id):
    url = f"https://scholar.google.com/citations?user={scholar_id}&hl=en"
    try:
        r = requests.get(url, headers=BROWSER_HEADERS, timeout=8)
        if r.status_code == 200 and "gsc_prf_in" in r.text:
            soup = BeautifulSoup(r.text, "html.parser")
            name_el = soup.find("div", id="gsc_prf_in")
            affil_el = soup.find("div", class_="gsc_prf_il")
            if not name_el:
                return None
            interests = [a.text.strip() for a in (soup.find("div", id="gsc_prf_int").find_all("a") if soup.find("div", id="gsc_prf_int") else [])]
            citations, h_index, i10_index = 0, 0, 0
            table = soup.find("table", id="gsc_rsb_st")
            if table:
                for row in table.find_all("tr")[1:]:
                    tds = row.find_all("td")
                    if len(tds) >= 2:
                        metric = tds[0].text.lower()
                        val = tds[1].text.strip().replace(",", "")
                        try:
                            if "citation" in metric: citations = int(val)
                            elif "h-index" in metric: h_index = int(val)
                            elif "i10" in metric: i10_index = int(val)
                        except ValueError:
                            pass
            return {
                "scholar_id": scholar_id,
                "name": name_el.text.strip(),
                "affiliation": affil_el.text.strip() if affil_el else "",
                "interests": interests,
                "citedby": citations,
                "h_index": h_index,
                "i10_index": i10_index,
                "profile_url": url,
                "source": "Google Scholar"
            }
    except Exception:
        pass
    return None

def scholarly_search_author(name, limit=5):
    """Search Google Scholar authors bypassing 302 login redirect via pub author_ids + OpenAlex fallback."""
    results = []
    name_tokens = set(name.lower().split())
    try:
        from scholarly import scholarly
        pub_search = scholarly.search_pubs(name)
        candidate_ids = []
        for _ in range(3):
            try:
                pub = next(pub_search)
                for aid in pub.get("author_id", []):
                    if aid and aid not in candidate_ids:
                        candidate_ids.append(aid)
            except StopIteration:
                break
        for aid in candidate_ids[:3]:
            prof = _fetch_direct_scholar_profile(aid)
            if prof:
                if name_tokens.intersection(set(prof["name"].lower().split())):
                    results.insert(0, prof)
                else:
                    results.append(prof)
    except Exception:
        pass

    # OpenAlex complement/fallback
    try:
        r = requests.get(f"https://api.openalex.org/authors?search={urllib.parse.quote(name)}&per_page={limit}", headers={"User-Agent": "AcademicStudio/2.2"}, timeout=8)
        if r.status_code == 200:
            for item in r.json().get("results", []):
                disp = item.get("display_name", "")
                if any(len(set(disp.lower().split()).intersection(set(a["name"].lower().split()))) >= 2 for a in results):
                    continue
                stats = item.get("summary_stats", {})
                affils = item.get("affiliations", [])
                results.append({
                    "scholar_id": item.get("id", "").split("/")[-1],
                    "name": disp,
                    "affiliation": affils[0].get("institution", {}).get("display_name", "") if affils else "",
                    "interests": [t.get("display_name") for t in item.get("topics", [])[:4]],
                    "citedby": item.get("cited_by_count", 0),
                    "h_index": stats.get("h_index", 0),
                    "i10_index": stats.get("i10_index", 0),
                    "source": "Google Scholar (Open Index)"
                })
    except Exception:
        pass
    return results[:limit]

def scholarly_search_articles(query, limit=5):
    results = []
    try:
        from scholarly import scholarly
        q = scholarly.search_pubs(query)
        for _ in range(limit):
            try:
                pub = next(q)
                bib = pub.get("bib", {})
                results.append({
                    "title": bib.get("title", ""),
                    "authors": bib.get("author", []),
                    "year": bib.get("pub_year", ""),
                    "venue": bib.get("venue", ""),
                    "citations": pub.get("num_citations", 0),
                    "url": pub.get("pub_url", ""),
                    "eprint_url": pub.get("eprint_url", "")
                })
            except StopIteration:
                break
    except Exception:
        pass
    return results

# --- 5. ORCID PUBLIC API v3.0 ---
def orcid_search_researchers(query, rows=5):
    parts = query.strip().split()
    q_expr = f"given-names:{parts[0]}* AND family-name:{parts[-1]}*" if len(parts) >= 2 else f"text:{query.strip()}*"
    r = requests.get(
        "https://pub.orcid.org/v3.0/expanded-search",
        params={"q": q_expr, "rows": rows},
        headers={"Accept": "application/json", "User-Agent": "AcademicStudio/2.2"},
        timeout=10
    )
    r.raise_for_status()
    return [{
        "orcid_id": it.get("orcid-id", ""),
        "name": f"{it.get('given-names', '')} {it.get('family-names', '')}".strip(),
        "institutions": it.get("institution-name", []),
        "profile_url": f"https://orcid.org/{it.get('orcid-id', '')}"
    } for it in r.json().get("expanded-result", [])]

def orcid_get_works(orcid_id, limit=20):
    r = requests.get(
        f"https://pub.orcid.org/v3.0/{orcid_id.strip()}/works",
        headers={"Accept": "application/json", "User-Agent": "AcademicStudio/2.2"},
        timeout=10
    )
    r.raise_for_status()
    works = []
    for grp in r.json().get("group", [])[:limit]:
        ws = (grp.get("work-summary") or [{}])[0]
        doi = None
        for eid in (ws.get("external-ids") or {}).get("external-id", []):
            if eid.get("external-id-type", "").lower() == "doi":
                doi = eid.get("external-id-value")
                break
        works.append({
            "title": ((ws.get("title") or {}).get("title") or {}).get("value", ""),
            "year": ((ws.get("publication-date") or {}).get("year") or {}).get("value", ""),
            "journal": (ws.get("journal-title") or {}).get("value", "") if isinstance(ws.get("journal-title"), dict) else "",
            "doi": doi
        })
    return works

# --- 6. SCOPUS AUTHOR SEARCH (OFFICIAL + OPEN INDEX) ---
def scopus_search_authors(query, api_key=None, limit=5):
    key = api_key or os.environ.get("SCOPUS_API_KEY") or os.environ.get("ELSEVIER_API_KEY")
    if key:
        try:
            parts = query.strip().split()
            sq = f"authlast({parts[-1]}) and authfirst({parts[0]})" if len(parts) >= 2 else f"authlast({query.strip()})"
            r = requests.get(
                "https://api.elsevier.com/content/search/author",
                params={"query": sq, "count": limit},
                headers={"X-ELS-APIKey": key, "Accept": "application/json"},
                timeout=10
            )
            if r.status_code == 200:
                entries = r.json().get("search-results", {}).get("entry", [])
                return [{
                    "scopus_id": e.get("dc:identifier", "").replace("AUTHOR_ID:", ""),
                    "name": f"{(e.get('preferred-name') or {}).get('given-name', '')} {(e.get('preferred-name') or {}).get('surname', '')}".strip(),
                    "affiliation": (e.get("affiliation-current") or {}).get("affiliation-name", ""),
                    "documents_count": int(e.get("document-count", 0) or 0),
                    "source": "Scopus (Elsevier Official)"
                } for e in entries if "error" not in e]
        except Exception:
            pass

    # Open Scopus registry fallback via OpenAlex
    r = requests.get(f"https://api.openalex.org/authors?search={urllib.parse.quote(query)}&per_page={limit}", headers={"User-Agent": "AcademicStudio/2.2"}, timeout=10)
    r.raise_for_status()
    out = []
    for a in r.json().get("results", []):
        ids = a.get("ids", {})
        scid = ids["scopus"].split("authorId=")[-1] if ids.get("scopus") else a.get("id", "").split("/")[-1].replace("A", "")
        affils = a.get("affiliations", [])
        out.append({
            "scopus_id": scid,
            "name": a.get("display_name", ""),
            "affiliation": affils[0].get("institution", {}).get("display_name", "") if affils else "",
            "documents_count": a.get("works_count", 0),
            "profile_url": f"https://www.scopus.com/authid/detail.uri?authorId={scid}",
            "source": "Scopus (Open Index)"
        })
    return out

# --- 7. PYZOTERO INTEGRATION ---
def zotero_get_client(library_id=None, library_type="user", api_key=None):
    from pyzotero import zotero
    library_id = library_id or os.environ.get("ZOTERO_LIBRARY_ID")
    api_key = api_key or os.environ.get("ZOTERO_API_KEY")
    library_type = library_type or os.environ.get("ZOTERO_LIBRARY_TYPE", "user")
    if not library_id or not api_key:
        raise ValueError("Zotero library_id and api_key are required.")
    return zotero.Zotero(library_id, library_type, api_key)

def zotero_list_recent(library_id=None, library_type="user", api_key=None, limit=5):
    zot = zotero_get_client(library_id, library_type, api_key)
    return [{
        "key": item.get("data", {}).get("key"),
        "title": item.get("data", {}).get("title"),
        "itemType": item.get("data", {}).get("itemType"),
        "date": item.get("data", {}).get("date"),
        "doi": item.get("data", {}).get("DOI")
    } for item in zot.top(limit=limit)]

def zotero_add_by_doi(doi, library_id=None, library_type="user", api_key=None, collection_key=None):
    zot = zotero_get_client(library_id, library_type, api_key)
    meta = crossref_get_work(doi)
    template = zot.item_template("journalArticle")
    template["title"] = meta.get("title", "")
    template["publicationTitle"] = meta.get("container_title", "")
    template["date"] = str(meta.get("published_year", ""))
    template["DOI"] = meta.get("doi", "")
    template["url"] = meta.get("URL", "")
    template["abstractNote"] = meta.get("abstract", "")
    creators = []
    for author_str in meta.get("authors", []):
        parts = author_str.split(" ")
        if len(parts) > 1:
            creators.append({"creatorType": "author", "firstName": " ".join(parts[:-1]), "lastName": parts[-1]})
        else:
            creators.append({"creatorType": "author", "name": author_str})
    if creators:
        template["creators"] = creators
    if collection_key:
        template["collections"] = [collection_key]
    created = zot.create_items([template])
    return {"status": "created", "created": created, "metadata": meta}

def main():
    parser = argparse.ArgumentParser(description="Academic Paper & Researcher Toolkit v2.2")
    subparsers = parser.add_subparsers(dest="command")

    p_meta = subparsers.add_parser("meta", help="Get metadata for a DOI from Crossref")
    p_meta.add_argument("doi")

    p_cites = subparsers.add_parser("citations", help="Get citations and references for a DOI")
    p_cites.add_argument("doi")

    p_search = subparsers.add_parser("search", help="Search papers by keyword in Crossref")
    p_search.add_argument("query")
    p_search.add_argument("--rows", type=int, default=5)

    p_gs = subparsers.add_parser("scholar-search", help="Search papers in Google Scholar")
    p_gs.add_argument("query")
    p_gs.add_argument("--limit", type=int, default=5)

    p_dwn = subparsers.add_parser("download", help="Download PDF via Open Access / Sci-Hub Fast CDN cascade")
    p_dwn.add_argument("doi")
    p_dwn.add_argument("--dir", default="papers")

    p_author = subparsers.add_parser("author", help="Search author in Google Scholar (login-free + OpenAlex)")
    p_author.add_argument("name")

    p_orcid = subparsers.add_parser("orcid", help="Search researchers or fetch works in ORCID v3.0")
    p_orcid.add_argument("query")
    p_orcid.add_argument("--works", action="store_true", help="Treat query as an ORCID iD and list works")

    p_scopus = subparsers.add_parser("scopus", help="Search authors in Scopus (official API or Open Index)")
    p_scopus.add_argument("query")
    p_scopus.add_argument("--api-key", help="Optional Elsevier Scopus API key")

    p_zlist = subparsers.add_parser("zotero-list", help="List recent items in Zotero")
    p_zlist.add_argument("--library-id")
    p_zlist.add_argument("--api-key")
    p_zlist.add_argument("--limit", type=int, default=5)

    p_zadd = subparsers.add_parser("zotero-add", help="Add DOI to Zotero with Crossref metadata")
    p_zadd.add_argument("doi")
    p_zadd.add_argument("--library-id")
    p_zadd.add_argument("--api-key")
    p_zadd.add_argument("--collection")

    args = parser.parse_args()

    if args.command == "meta":
        res = crossref_get_work(args.doi)
    elif args.command == "citations":
        res = crossref_get_citations(args.doi)
    elif args.command == "search":
        res = crossref_search(args.query, rows=args.rows)
    elif args.command == "scholar-search":
        res = scholarly_search_articles(args.query, limit=args.limit)
    elif args.command == "download":
        res = download_paper_cascaded(args.doi, output_dir=args.dir)
    elif args.command == "author":
        res = scholarly_search_author(args.name)
    elif args.command == "orcid":
        res = orcid_get_works(args.query) if args.works else orcid_search_researchers(args.query)
    elif args.command == "scopus":
        res = scopus_search_authors(args.query, api_key=args.api_key)
    elif args.command == "zotero-list":
        res = zotero_list_recent(library_id=args.library_id, api_key=args.api_key, limit=args.limit)
    elif args.command == "zotero-add":
        res = zotero_add_by_doi(args.doi, library_id=args.library_id, api_key=args.api_key, collection_key=args.collection)
    else:
        parser.print_help()
        return

    print(json.dumps(res, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
