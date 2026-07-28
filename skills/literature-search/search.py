#!/usr/bin/env python3
"""Literature search tool for biological/biomedical databases."""

import argparse
import os
import sys
from xml.etree import ElementTree

import requests

NCBI_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
EUPMC_BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
BIORXIV_BASE = "https://api.biorxiv.org"
MEDRXIV_BASE = "https://api.medrxiv.org"
ARXIV_BASE = "https://export.arxiv.org/api"

DEFAULT_EMAIL = "opencode@example.com"
HTTP_TIMEOUT = 30


def _requests_get(url, params=None):
    return requests.get(url, params=params, timeout=HTTP_TIMEOUT)


def ncbi_esearch(db, term, max_results, email, api_key, sort_recent=False):
    email = email or DEFAULT_EMAIL
    if not api_key:
        api_key = os.environ.get("NCBI_API_KEY")
    try:
        return _ncbi_esearch_biopython(db, term, max_results, email, api_key, sort_recent)
    except ImportError:
        return _ncbi_esearch_requests(db, term, max_results, email, api_key, sort_recent)


def _ncbi_esearch_biopython(db, term, max_results, email, api_key, sort_recent):
    from Bio import Entrez
    Entrez.email = email
    if api_key:
        Entrez.api_key = api_key
    try:
        handle = Entrez.esearch(db=db, term=term, retmax=str(max_results),
                                 sort="date" if sort_recent else "relevance")
        records = Entrez.read(handle)
        handle.close()
        return records.get("IdList", [])
    except Exception as e:
        print(f"Bio.Entrez esearch error: {e}, falling back to requests API")
        return _ncbi_esearch_requests(db, term, max_results, email, api_key, sort_recent)


def _ncbi_esearch_requests(db, term, max_results, email, api_key, sort_recent):
    params = {"db": db, "term": term, "retmax": max_results, "retmode": "json", "email": email}
    if api_key:
        params["api_key"] = api_key
    if sort_recent:
        params["sort"] = "date"
    r = _requests_get(f"{NCBI_BASE}/esearch.fcgi", params)
    r.raise_for_status()
    return r.json().get("esearchresult", {}).get("idlist", [])


def ncbi_efetch(db, ids, email, api_key):
    email = email or DEFAULT_EMAIL
    if not api_key:
        api_key = os.environ.get("NCBI_API_KEY")
    try:
        return _ncbi_efetch_biopython(db, ids, email, api_key)
    except (ImportError, Exception):
        return _ncbi_efetch_requests(db, ids, email, api_key)


def _ncbi_efetch_biopython(db, ids, email, api_key):
    from Bio import Entrez
    Entrez.email = email
    if api_key:
        Entrez.api_key = api_key
    handle = Entrez.efetch(db=db, id=",".join(ids), retmode="xml")
    xml_data = handle.read()
    handle.close()
    return xml_data


def _ncbi_efetch_requests(db, ids, email, api_key):
    params = {"db": db, "id": ",".join(ids), "retmode": "xml", "email": email}
    if api_key:
        params["api_key"] = api_key
    r = _requests_get(f"{NCBI_BASE}/efetch.fcgi", params)
    r.raise_for_status()
    return r.text


def parse_pubmed_xml(xml_str):
    root = ElementTree.fromstring(xml_str)
    results = []
    for article in root.findall(".//PubmedArticle"):
        try:
            pmid_elem = article.find(".//PMID")
            pmid = pmid_elem.text if pmid_elem is not None else "N/A"

            title_elem = article.find(".//ArticleTitle")
            title = ""
            if title_elem is not None:
                title = "".join(title_elem.itertext())

            authors = []
            for author in article.findall(".//Author"):
                last = author.findtext("LastName") or ""
                fore = author.findtext("ForeName") or ""
                if last:
                    authors.append(f"{last} {fore}".strip())

            journal_elem = article.find(".//Journal/Title")
            journal = journal_elem.text if journal_elem is not None else "N/A"

            pubdate_elem = article.find(".//PubDate")
            year = "N/A"
            if pubdate_elem is not None:
                y = pubdate_elem.findtext("Year")
                if y:
                    year = y
                else:
                    mpd = pubdate_elem.findtext("MedlineDate")
                    if mpd:
                        year = mpd[:4]

            doi = "N/A"
            for eid in article.findall(".//ELocationID[@EIdType='doi']"):
                doi = eid.text or "N/A"

            abstract_elems = article.findall(".//AbstractText")
            abstract = ""
            if abstract_elems:
                parts = []
                for a in abstract_elems:
                    label = a.get("Label", "")
                    text = "".join(a.itertext())
                    parts.append(f"{label}: {text}" if label else text)
                abstract = " ".join(parts)

            results.append(dict(
                source="PubMed", pmid=pmid, title=title.strip(),
                authors=authors, journal=journal, year=year,
                doi=doi, abstract=abstract[:500],
            ))
        except Exception:
            continue
    return results


def search_pubmed(query, max_results, email, api_key, sort_recent):
    try:
        ids = ncbi_esearch("pubmed", query, max_results, email, api_key, sort_recent)
    except Exception as e:
        print(f"PubMed search failed: {e}")
        print("Try using --db eupmc instead (Europe PMC often works better from China).")
        return []
    if not ids:
        print("No PubMed results found.")
        return []
    try:
        xml_data = ncbi_efetch("pubmed", ids, email, api_key)
    except Exception as e:
        print(f"PubMed fetch failed: {e}")
        return []
    return parse_pubmed_xml(xml_data)


def search_eupmc(query, max_results, fulltext_only):
    params = {"query": query, "resultType": "core", "pageSize": max_results, "format": "json"}
    if fulltext_only:
        params["query"] = f"(OPEN_ACCESS:y AND {query})"
    r = _requests_get(f"{EUPMC_BASE}/search", params)
    r.raise_for_status()
    data = r.json()
    results = []
    for item in data.get("resultList", {}).get("result", []):
        results.append(dict(
            source="Europe PMC",
            pmid=item.get("pmid", "N/A"),
            doi=item.get("doi", "N/A"),
            title=item.get("title", "N/A"),
            authors=item.get("authorString", "N/A").split(", "),
            journal=item.get("journalTitle", "N/A"),
            year=item.get("pubYear", "N/A"),
            abstract=(item.get("abstractText", "") or "")[:500],
        ))
    return results


def search_rxiv(server, query, max_results):
    from datetime import date, timedelta
    base = BIORXIV_BASE if server == "biorxiv" else MEDRXIV_BASE
    end_date = date.today()
    start_date = end_date - timedelta(days=90)
    interval = f"{start_date.isoformat()}/{end_date.isoformat()}"
    cursor = 0
    all_results = []
    keywords = [w.lower() for w in query.split() if len(w) > 1]

    while len(all_results) < max_results:
        r = _requests_get(f"{base}/details/{server}/{interval}/{cursor}/json")
        if r.status_code != 200:
            break
        data = r.json()
        collection = data.get("collection", [])
        if not collection:
            break
        for item in collection:
            title = (item.get("title") or "").lower()
            abstract = (item.get("abstract") or "").lower()
            if not keywords or any(kw in title or kw in abstract for kw in keywords):
                all_results.append(dict(
                    source=server,
                    doi=item.get("doi", "N/A"),
                    title=item.get("title", "N/A"),
                    authors=item.get("authors", "N/A"),
                    date=item.get("date", "N/A"),
                    category=item.get("category", "N/A"),
                    abstract=(item.get("abstract") or "")[:500],
                ))
        cursor += len(collection)
        total_raw = data.get("messages", [{}])[0].get("total", 0)
        total = int(total_raw) if total_raw is not None else 0
        if cursor >= total or total == 0:
            break
    return all_results[:max_results]


def search_arxiv(query, max_results):
    params = {"search_query": f"all:{query}", "start": 0, "max_results": max_results,
              "sortBy": "relevance"}
    r = _requests_get(f"{ARXIV_BASE}/query", params)
    r.raise_for_status()
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    root = ElementTree.fromstring(r.text)
    results = []
    for entry in root.findall("atom:entry", ns):
        title = (entry.findtext("atom:title", namespaces=ns) or "N/A").strip()
        summary = (entry.findtext("atom:summary", namespaces=ns) or "")[:500].strip()
        arxiv_id = ""
        for link in entry.findall("atom:link", ns):
            href = link.get("href", "")
            if "/abs/" in href:
                arxiv_id = href.rsplit("/abs/", 1)[-1]
        published = entry.findtext("atom:published", namespaces=ns) or "N/A"
        year = published[:4] if published != "N/A" else "N/A"
        authors = []
        for a in entry.findall("atom:author", ns):
            name = a.findtext("atom:name", namespaces=ns) or ""
            if name:
                authors.append(name)
        results.append(dict(
            source="arXiv", id=arxiv_id, title=title,
            authors=authors, year=year, published=published, abstract=summary,
        ))
    return results


def display_results(results):
    if not results:
        print("\nNo results found.")
        return

    print(f"\n{'='*80}")
    print(f"Found {len(results)} result(s):")
    print(f"{'='*80}\n")

    for i, paper in enumerate(results, 1):
        source = paper.get("source", "N/A")
        title = paper.get("title", "N/A")
        authors = paper.get("authors", [])
        if isinstance(authors, str):
            authors = authors.split(", ")
        authors_str = ", ".join(authors[:5])
        if len(authors) > 5:
            authors_str += " et al."
        journal = paper.get("journal", "N/A")
        year = paper.get("year", paper.get("date", "N/A"))
        doi = paper.get("doi", paper.get("id", "N/A"))
        abstract = paper.get("abstract", "N/A")
        pmid = paper.get("pmid", "")
        eid = f"PMID: {pmid}" if pmid else f"DOI: {doi}"

        print(f"[{i}] {title}")
        print(f"    Source: {source}")
        print(f"    Authors: {authors_str}")
        print(f"    Journal: {journal}  |  Year: {year}")
        print(f"    {eid}")
        if abstract and abstract != "N/A":
            preview = abstract[:300] + ("..." if len(abstract) > 300 else "")
            print(f"    Abstract: {preview}")
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Search biological/biomedical literature databases.")
    parser.add_argument("query", help="Search keywords, PMID, or DOI")
    parser.add_argument("--db", default="pubmed",
                        choices=["pubmed", "eupmc", "biorxiv", "medrxiv", "arxiv"],
                        help="Database to search (default: pubmed)")
    parser.add_argument("--max", type=int, default=10, help="Max results (default: 10)")
    parser.add_argument("--recent", action="store_true", help="Sort by most recent")
    parser.add_argument("--author", action="store_true", help="Search by author name")
    parser.add_argument("--fulltext", action="store_true",
                        help="Europe PMC: open-access only")
    parser.add_argument("--id-type", choices=["pmid", "doi"],
                        help="Fetch specific paper by ID")
    parser.add_argument("--email", help="Your email (recommended for NCBI)")
    parser.add_argument("--ncbi-key", help="NCBI API key for higher rate limits")

    args = parser.parse_args()
    query = args.query

    if args.id_type:
        if args.id_type == "pmid":
            if args.db != "pubmed":
                print("PMID lookup only works with --db pubmed")
                sys.exit(1)
            query = f"{query}[uid]"
        elif args.id_type == "doi":
            if args.db == "pubmed":
                query = f"{query}[doi]"
            elif args.db == "eupmc":
                query = f"DOI:{query}"

    if args.author and args.db == "pubmed":
        query = f"{query}[author]"

    db_map = {
        "pubmed": lambda: search_pubmed(query, args.max, args.email, args.ncbi_key, args.recent),
        "eupmc": lambda: search_eupmc(query, args.max, args.fulltext),
        "biorxiv": lambda: search_rxiv("biorxiv", query, args.max),
        "medrxiv": lambda: search_rxiv("medrxiv", query, args.max),
        "arxiv": lambda: search_arxiv(query, args.max),
    }

    try:
        results = db_map[args.db]()
    except requests.exceptions.ConnectionError as e:
        print(f"Network error: {e}")
        print("Tip: If you are in China, PubMed may need a VPN. Try --db eupmc instead.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    display_results(results)


if __name__ == "__main__":
    main()
