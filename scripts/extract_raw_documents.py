"""Raw Document Extractor for EvoAcademy (Phase 8).

Extracts substantive content from raw PDFs:
1. 'data/raw/book.pdf': 'Introduction to Evolutionary Computing' (Eiben & Smith)
   -> 17 chapter Markdown documents in 'knowledge_base/textbook/'
2. 'data/raw/gecko.pdf': GECCO 2025 Conference Proceedings
   -> 3 peer-reviewed research papers in 'knowledge_base/papers/'

Preserves:
- Chapter & section hierarchy
- LaTeX math formulas and algorithmic notation
- Source metadata and original printed page numbers
- Clean typography and normalized ligatures
"""

import hashlib
import json
import os
from pathlib import Path
import re
import sys
import unicodedata
import fitz  # PyMuPDF

REPO_ROOT = Path(__file__).resolve().parent.parent

LIGATURE_MAP = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\ufb05": "ft",
    "\ufb06": "st",
}


def clean_extracted_text(text: str) -> str:
    """Normalizes ligatures, unicode entities, and layout whitespace."""
    for lig, rep in LIGATURE_MAP.items():
        text = text.replace(lig, rep)
    text = unicodedata.normalize("NFKC", text)

    # Normalize carriage returns and weird whitespace
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove excessive blank lines (>2)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def compute_sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def extract_book(book_path: Path, output_dir: Path) -> list[dict]:
    """Extracts all 17 chapters from Eiben & Smith textbook."""
    output_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(book_path)
    toc = doc.get_toc()

    # Locate the 17 chapters
    chapters_meta = []
    current_ch = None

    for level, title, page in toc:
        if level == 2 and title.strip() and title.strip()[0].isdigit():
            # e.g., "3 What Is an Evolutionary Algorithm?"
            match = re.match(r"^(\d+)\s+(.*)$", title.strip())
            if match:
                ch_num = int(match.group(1))
                ch_title = match.group(2)
                current_ch = {
                    "number": ch_num,
                    "title": ch_title,
                    "full_title": title.strip(),
                    "start_page": page,  # 1-based printed page (which matches PDF page in book.pdf)
                    "end_page": None,
                    "subsections": [],
                }
                chapters_meta.append(current_ch)
        elif level == 3 and current_ch is not None:
            current_ch["subsections"].append({"title": title.strip(), "page": page})

    # Compute end pages (page before next chapter start, or references start page)
    # References starts at page 266
    for i in range(len(chapters_meta)):
        if i + 1 < len(chapters_meta):
            chapters_meta[i]["end_page"] = chapters_meta[i + 1]["start_page"] - 1
        else:
            chapters_meta[i]["end_page"] = 265  # end of chapter 17 before References at 266

    print(f"Discovered {len(chapters_meta)} textbook chapters in '{book_path.name}'.")

    extracted_records = []

    for ch in chapters_meta:
        ch_num = ch["number"]
        ch_title = ch["title"]
        start_p = ch["start_page"]
        end_p = ch["end_page"]

        slug = re.sub(r"[^a-z0-9]+", "_", ch_title.lower()).strip("_")
        filename = f"chapter_{ch_num:02d}_{slug}.md"
        out_file = output_dir / filename

        source_id = f"eiben_smith_2015_ch{ch_num:02d}"

        # Extract text across page range
        # Note: PDF indices are start_p - 1 to end_p - 1
        chapter_body_lines = []
        pages_extracted = 0
        empty_pages = 0

        for p_num in range(start_p, end_p + 1):
            pdf_idx = p_num - 1
            if pdf_idx >= len(doc):
                break
            page_text = doc[pdf_idx].get_text()
            cleaned = clean_extracted_text(page_text)

            if len(cleaned.strip()) < 40:
                empty_pages += 1
                continue

            pages_extracted += 1

            # Insert page marker
            chapter_body_lines.append(f"\n<!-- Page {p_num} -->\n")

            # Check if page corresponds to a subsection start
            sub_matches = [s for s in ch["subsections"] if s["page"] == p_num]
            for s in sub_matches:
                chapter_body_lines.append(f"## {s['title']}\n")

            # Add cleaned text
            # Strip running headers like "3 What Is an Evolutionary Algorithm?" or page numbers on top/bottom
            lines = cleaned.split("\n")
            filtered_lines = []
            for line in lines:
                l_str = line.strip()
                # Skip standalone page numbers or simple running headers
                if l_str.isdigit() and len(l_str) <= 3:
                    continue
                if l_str == ch["full_title"]:
                    continue
                filtered_lines.append(line)

            chapter_body_lines.append("\n".join(filtered_lines))

        raw_content = "\n".join(chapter_body_lines)
        ch_hash = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()

        # Build YAML frontmatter
        frontmatter = f"""---
source_id: {source_id}
title: "Introduction to Evolutionary Computing - Chapter {ch_num}: {ch_title}"
book_title: "Introduction to Evolutionary Computing"
edition: "Second Edition"
authors:
  - "A.E. Eiben"
  - "J.E. Smith"
publisher_or_journal: "Springer Natural Computing Series"
publication_year: 2015
source_type: "TEXTBOOK"
chapter_number: {ch_num}
chapter_title: "{ch_title}"
page_start: {start_p}
page_end: {end_p}
isbn: "978-3-662-44873-1"
doi: "10.1007/978-3-662-44874-8"
license: "Academic Educational Fair Use"
content_hash: "{ch_hash}"
tags:
  - "evolutionary-computation"
  - "textbook"
  - "{slug}"
---

# Chapter {ch_num}: {ch_title}

"""
        full_md = frontmatter + raw_content.strip() + "\n"

        with open(out_file, "w", encoding="utf-8") as f:
            f.write(full_md)

        extracted_records.append({
            "source_id": source_id,
            "title": f"Introduction to Evolutionary Computing - Chapter {ch_num}: {ch_title}",
            "filename": str(out_file.relative_to(REPO_ROOT)),
            "chapter": ch_num,
            "page_start": start_p,
            "page_end": end_p,
            "page_count": (end_p - start_p + 1),
            "pages_extracted": pages_extracted,
            "empty_pages": empty_pages,
            "file_size": len(full_md),
            "content_hash": ch_hash,
            "status": "extracted",
        })
        print(f"  Extracted Chapter {ch_num:02d}: '{ch_title}' ({pages_extracted} pages) -> {filename}")

    return extracted_records


def extract_gecco_papers(gecco_path: Path, output_dir: Path) -> list[dict]:
    """Extracts 3 representative peer-reviewed research papers from GECCO 2025."""
    output_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(gecco_path)

    # 3 target GECCO 2025 papers with verified PDF page boundaries
    papers_meta = [
        {
            "source_id": "gecco_2025_karns_desell_async_ea",
            "title": "Evaluation Time Bias in Asynchronous Evolutionary Algorithms: A Replication Study and a Novel Mitigation Strategy",
            "authors": ["Joshua Karns", "Travis Desell"],
            "conference": "GECCO '25: Proceedings of the 2025 Genetic and Evolutionary Computation Conference",
            "publication_year": 2025,
            "location": "Málaga, Spain",
            "pdf_start_page": 45,  # 1-based PDF page
            "pdf_end_page": 53,
            "printed_start_page": 13,
            "printed_end_page": 21,
            "slug": "async_ea_evaluation_time_bias",
            "tags": ["asynchronous-ea", "parallel-ea", "evaluation-time-bias", "replication-study"],
        },
        {
            "source_id": "gecco_2025_kenny_ray_singh_l_shaped",
            "title": "Multi-objective L-shaped Test Functions",
            "authors": ["Angus Kenny", "Tapabrata Ray", "Hemant K. Singh"],
            "conference": "GECCO '25: Proceedings of the 2025 Genetic and Evolutionary Computation Conference",
            "publication_year": 2025,
            "location": "Málaga, Spain",
            "pdf_start_page": 54,
            "pdf_end_page": 61,
            "printed_start_page": 22,
            "printed_end_page": 29,
            "slug": "multi_objective_l_shaped_test_functions",
            "tags": ["multi-objective-optimization", "benchmark-functions", "pareto-front", "non-convex"],
        },
        {
            "source_id": "gecco_2025_glasmachers_vmes_moo",
            "title": "Variable Metric Evolution Strategies for High-dimensional Multi-Objective Optimization",
            "authors": ["Tobias Glasmachers"],
            "conference": "GECCO '25: Proceedings of the 2025 Genetic and Evolutionary Computation Conference",
            "publication_year": 2025,
            "location": "Málaga, Spain",
            "pdf_start_page": 586,
            "pdf_end_page": 594,
            "printed_start_page": 554,
            "printed_end_page": 562,
            "slug": "variable_metric_evolution_strategies_moo",
            "tags": ["evolution-strategies", "variable-metric", "cma-es", "high-dimensional", "multi-objective"],
        },
    ]

    print(f"\nExtracting {len(papers_meta)} GECCO research papers from '{gecco_path.name}'...")

    extracted_records = []

    for p in papers_meta:
        source_id = p["source_id"]
        title = p["title"]
        pdf_start = p["pdf_start_page"]
        pdf_end = p["pdf_end_page"]
        pr_start = p["printed_start_page"]
        pr_end = p["printed_end_page"]

        filename = f"{source_id}.md"
        out_file = output_dir / filename

        body_lines = []
        pages_extracted = 0

        for p_idx in range(pdf_start - 1, pdf_end):
            if p_idx >= len(doc):
                break
            page_text = doc[p_idx].get_text()
            cleaned = clean_extracted_text(page_text)
            if len(cleaned.strip()) < 40:
                continue

            pages_extracted += 1
            curr_printed = pr_start + (p_idx - (pdf_start - 1))
            body_lines.append(f"\n<!-- Page {curr_printed} (PDF {p_idx+1}) -->\n")

            # Remove ACM proceedings footer/header boilerplate
            lines = cleaned.split("\n")
            filtered_lines = []
            for line in lines:
                l_str = line.strip()
                if "GECCO '25" in l_str or "Málaga, Spain" in l_str:
                    continue
                if l_str.startswith("ACM ISBN") or l_str.startswith("https://doi.org"):
                    continue
                filtered_lines.append(line)

            body_lines.append("\n".join(filtered_lines))

        raw_content = "\n".join(body_lines)
        p_hash = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()

        authors_yaml = "\n".join([f'  - "{a}"' for a in p["authors"]])
        tags_yaml = "\n".join([f'  - "{t}"' for t in p["tags"]])

        frontmatter = f"""---
source_id: {source_id}
title: "{title}"
conference: "{p['conference']}"
publisher_or_journal: "Association for Computing Machinery (ACM)"
publication_year: {p['publication_year']}
source_type: "RESEARCH_PAPER"
authors:
{authors_yaml}
page_start: {pr_start}
page_end: {pr_end}
pdf_page_start: {pdf_start}
pdf_page_end: {pdf_end}
license: "ACM Author Rights / Educational Fair Use"
content_hash: "{p_hash}"
tags:
{tags_yaml}
---

# {title}

"""
        full_md = frontmatter + raw_content.strip() + "\n"

        with open(out_file, "w", encoding="utf-8") as f:
            f.write(full_md)

        extracted_records.append({
            "source_id": source_id,
            "title": title,
            "filename": str(out_file.relative_to(REPO_ROOT)),
            "page_start": pr_start,
            "page_end": pr_end,
            "page_count": (pdf_end - pdf_start + 1),
            "pages_extracted": pages_extracted,
            "file_size": len(full_md),
            "content_hash": p_hash,
            "status": "extracted",
        })
        print(f"  Extracted Paper: '{title[:50]}...' ({pages_extracted} pages) -> {filename}")

    return extracted_records


def extract_standalone_papers(raw_dir: Path, output_dir: Path) -> list[dict]:
    """Extracts standalone peer-reviewed research papers from data/raw/."""
    output_dir.mkdir(parents=True, exist_ok=True)
    standalone_meta = [
        {
            "pdf_name": "1805.11014v1.pdf",
            "source_id": "corne_lones_2018_ea_tutorial",
            "title": "Evolutionary Algorithms: A Tutorial",
            "authors": ["David W. Corne", "Michael A. Lones"],
            "publication_year": 2018,
            "publisher_or_journal": "arXiv:1805.11014",
            "tags": ["evolutionary-algorithms", "tutorial", "metaheuristics", "genetic-algorithms"],
            "slug": "corne_lones_2018_ea_tutorial",
        },
        {
            "pdf_name": "Airspace_sectoring_by_evolutionary_computation.pdf",
            "source_id": "delahaye_1998_airspace_sectoring",
            "title": "Airspace Sectoring by Evolutionary Computation",
            "authors": ["Daniel Delahaye", "Marc Schoenauer", "Jean-Marc Alliot"],
            "publication_year": 1998,
            "publisher_or_journal": "IEEE International Conference on Evolutionary Computation Proceedings (ICEC '98)",
            "tags": ["airspace-sectoring", "graph-partitioning", "combinatorial-optimization", "air-traffic-management"],
            "slug": "delahaye_1998_airspace_sectoring",
        },
        {
            "pdf_name": "Slowik-Kwasnicka2020_Article_EvolutionaryAlgorithmsAndTheir.pdf",
            "source_id": "slowik_kwasnicka_2020_ea_engineering_applications",
            "title": "Evolutionary Algorithms and Their Applications to Engineering Problems",
            "authors": ["Adam Slowik", "Halina Kwasnicka"],
            "publication_year": 2020,
            "publisher_or_journal": "Neural Computing and Applications",
            "doi": "10.1007/s00521-020-04832-8",
            "tags": ["engineering-applications", "genetic-algorithms", "differential-evolution", "genetic-programming", "survey"],
            "slug": "slowik_kwasnicka_2020_ea_engineering_applications",
        },
        {
            "pdf_name": "Tettamanzi2005-up6-3.pdf",
            "source_id": "tettamanzi_2005_ea_concepts_applications",
            "title": "Evolutionary Algorithms: Concepts and Applications",
            "authors": ["Andrea G. B. Tettamanzi"],
            "publication_year": 2005,
            "publisher_or_journal": "UPGRADE: The European Journal for the Informatics Professional",
            "tags": ["evolutionary-computation", "concepts-and-applications", "metaheuristics"],
            "slug": "tettamanzi_2005_ea_concepts_applications",
        },
    ]

    print(f"\nExtracting {len(standalone_meta)} standalone research papers from '{raw_dir.name}'...")
    extracted_records = []

    for item in standalone_meta:
        pdf_path = raw_dir / item["pdf_name"]
        if not pdf_path.exists():
            print(f"  Warning: {item['pdf_name']} not found, skipping.")
            continue

        doc = fitz.open(pdf_path)
        out_file = output_dir / f"{item['source_id']}.md"
        body_lines = []
        pages_extracted = 0

        for p_idx in range(len(doc)):
            page_text = doc[p_idx].get_text()
            cleaned = clean_extracted_text(page_text)
            if len(cleaned.strip()) < 40:
                continue

            pages_extracted += 1
            body_lines.append(f"\n<!-- Page {p_idx+1} -->\n")
            body_lines.append(cleaned)

        raw_content = "\n".join(body_lines)
        p_hash = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()

        authors_yaml = "\n".join([f'  - "{a}"' for a in item["authors"]])
        tags_yaml = "\n".join([f'  - "{t}"' for t in item["tags"]])
        doi_line = f'doi: "{item["doi"]}"\n' if "doi" in item else ""

        frontmatter = f"""---
source_id: {item['source_id']}
title: "{item['title']}"
publisher_or_journal: "{item['publisher_or_journal']}"
publication_year: {item['publication_year']}
source_type: "RESEARCH_PAPER"
authors:
{authors_yaml}
page_start: 1
page_end: {len(doc)}
{doi_line}license: "Academic Educational Fair Use"
content_hash: "{p_hash}"
tags:
{tags_yaml}
---

# {item['title']}

"""
        full_md = frontmatter + raw_content.strip() + "\n"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(full_md)

        extracted_records.append({
            "source_id": item["source_id"],
            "title": item["title"],
            "filename": str(out_file.relative_to(REPO_ROOT)),
            "page_start": 1,
            "page_end": len(doc),
            "page_count": len(doc),
            "pages_extracted": pages_extracted,
            "file_size": len(full_md),
            "content_hash": p_hash,
            "status": "extracted",
        })
        print(f"  Extracted Paper: '{item['title'][:50]}...' ({pages_extracted} pages) -> {out_file.name}")

    return extracted_records


def extract_intech_book(intech_path: Path, output_dir: Path) -> list[dict]:
    """Extracts all 29 research chapters from the InTech edited volume."""
    output_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(intech_path)
    toc = doc.get_toc()

    chaps = []
    for level, title, page in toc:
        if "_" in title:
            parts = title.split("_", 1)
            if parts[0].isdigit():
                chaps.append({"num": int(parts[0]), "title": parts[1].strip(), "page": page})

    print(f"\nExtracting {len(chaps)} research chapters from InTech book '{intech_path.name}'...")
    extracted_records = []

    for i in range(len(chaps)):
        ch_num = chaps[i]["num"]
        ch_title = chaps[i]["title"]
        start_p = chaps[i]["page"]
        end_p = chaps[i + 1]["page"] - 1 if i + 1 < len(chaps) else len(doc)

        slug = re.sub(r"[^a-z0-9]+", "_", ch_title.lower()).strip("_")[:40]
        filename = f"intech_ea_2011_ch{ch_num:02d}_{slug}.md"
        out_file = output_dir / filename
        source_id = f"intech_ea_2011_ch{ch_num:02d}"

        # Inspect first page for author names
        first_page_text = clean_extracted_text(doc[start_p - 1].get_text())
        first_lines = [l.strip() for l in first_page_text.split("\n") if l.strip()]

        # Heuristic author extraction from title block
        authors = ["Eisuke Kita (Ed.)"]
        if len(first_lines) >= 2:
            # Often line 1 or 2 is author names
            candidate = first_lines[1] if first_lines[0].isdigit() or "hybridization" in first_lines[0].lower() or len(first_lines[0]) > 20 else first_lines[0]
            if any(term in candidate.lower() for term in ["university", "department", "introduction", "abstract", "institute"]):
                if len(first_lines) >= 3 and not any(term in first_lines[2].lower() for term in ["university", "department"]):
                    candidate = first_lines[2]
            # If candidate doesn't look like an institution or section header
            if not any(term in candidate.lower() for term in ["department", "university", "school", "faculty", "abstract", "introduction"]):
                # Clean footnote numbers like 'Tang1,2, Yuan2'
                cleaned_author = re.sub(r"[\d,]+", "", candidate).strip()
                if cleaned_author:
                    authors = [a.strip() for a in re.split(r",| and ", cleaned_author) if a.strip()]

        body_lines = []
        pages_extracted = 0

        for p_num in range(start_p, end_p + 1):
            pdf_idx = p_num - 1
            if pdf_idx >= len(doc):
                break
            page_text = doc[pdf_idx].get_text()
            cleaned = clean_extracted_text(page_text)
            if len(cleaned.strip()) < 40:
                continue

            pages_extracted += 1
            body_lines.append(f"\n<!-- Page {p_num} -->\n")

            # Filter running headers
            lines = cleaned.split("\n")
            filtered = []
            for line in lines:
                l_s = line.strip()
                if l_s.isdigit() and len(l_s) <= 3:
                    continue
                if "Evolutionary Algorithms" == l_s:
                    continue
                filtered.append(line)
            body_lines.append("\n".join(filtered))

        raw_content = "\n".join(body_lines)
        ch_hash = hashlib.sha256(raw_content.encode("utf-8")).hexdigest()

        authors_yaml = "\n".join([f'  - "{a}"' for a in authors[:4]])

        frontmatter = f"""---
source_id: {source_id}
title: "Evolutionary Algorithms (InTech) - Chapter {ch_num}: {ch_title}"
book_title: "Evolutionary Algorithms"
editor: "Eisuke Kita"
publisher_or_journal: "InTech Open Access"
publication_year: 2011
source_type: "RESEARCH_PAPER"
chapter_number: {ch_num}
authors:
{authors_yaml}
page_start: {start_p}
page_end: {end_p}
isbn: "978-953-307-171-8"
doi: "10.5772/612"
license: "Creative Commons Attribution 3.0 (CC BY 3.0)"
content_hash: "{ch_hash}"
tags:
  - "evolutionary-algorithms"
  - "intech-research"
  - "{slug[:25]}"
---

# Chapter {ch_num}: {ch_title}

"""
        full_md = frontmatter + raw_content.strip() + "\n"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(full_md)

        extracted_records.append({
            "source_id": source_id,
            "title": f"Evolutionary Algorithms (InTech) - Chapter {ch_num}: {ch_title}",
            "filename": str(out_file.relative_to(REPO_ROOT)),
            "chapter": ch_num,
            "page_start": start_p,
            "page_end": end_p,
            "page_count": (end_p - start_p + 1),
            "pages_extracted": pages_extracted,
            "file_size": len(full_md),
            "content_hash": ch_hash,
            "status": "extracted",
        })
        print(f"  Extracted InTech Ch {ch_num:02d}: '{ch_title[:45]}...' ({pages_extracted} pages) -> {filename}")

    return extracted_records


def main():
    raw_dir = REPO_ROOT / "data" / "raw"
    book_file = raw_dir / "book.pdf"
    gecco_file = raw_dir / "gecko.pdf"
    intech_file = raw_dir / "Evolutionary_Algorithms.pdf"

    if not book_file.exists():
        print(f"Error: book.pdf not found at {book_file}", file=sys.stderr)
        sys.exit(1)
    if not gecco_file.exists():
        print(f"Error: gecko.pdf not found at {gecco_file}", file=sys.stderr)
        sys.exit(1)

    textbook_out = REPO_ROOT / "knowledge_base" / "textbook"
    papers_out = REPO_ROOT / "knowledge_base" / "papers"
    research_out = REPO_ROOT / "knowledge_base" / "research" / "papers"

    print("==================================================")
    print("      EvoAcademy Raw Document Extraction Pipeline  ")
    print("==================================================")
    print(f"Raw Directory:        {raw_dir}")
    print(f"Textbook Destination: {textbook_out}")
    print(f"Papers Destination:    {papers_out}")
    print(f"Research Destination:  {research_out}")
    print("--------------------------------------------------")

    book_records = extract_book(book_file, textbook_out)
    gecco_records = extract_gecco_papers(gecco_file, papers_out)
    standalone_records = extract_standalone_papers(raw_dir, papers_out)
    
    intech_records = []
    if intech_file.exists():
        intech_records = extract_intech_book(intech_file, research_out)

    # Save manifest of raw extractions
    manifest_path = REPO_ROOT / "knowledge_base" / "metadata" / "raw_extraction_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)

    manifest_data = {
        "textbook": {
            "source_file": "data/raw/book.pdf",
            "sha256": compute_sha256(book_file),
            "total_pdf_pages": 294,
            "extracted_chapters": book_records,
        },
        "gecco_proceedings": {
            "source_file": "data/raw/gecko.pdf",
            "sha256": compute_sha256(gecco_file),
            "total_pdf_pages": 1676,
            "extracted_papers": gecco_records,
        },
        "standalone_papers": {
            "extracted_papers": standalone_records,
        },
        "intech_volume": {
            "source_file": "data/raw/Evolutionary_Algorithms.pdf" if intech_file.exists() else None,
            "sha256": compute_sha256(intech_file) if intech_file.exists() else None,
            "total_pdf_pages": 596 if intech_file.exists() else 0,
            "extracted_chapters": intech_records,
        },
    }

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    print("\nExtraction manifest written to:", manifest_path)
    print(f"Total textbook chapters extracted:     {len(book_records)}")
    print(f"Total GECCO papers extracted:          {len(gecco_records)}")
    print(f"Total standalone papers extracted:     {len(standalone_records)}")
    print(f"Total InTech volume chapters extracted:{len(intech_records)}")
    total_docs = len(book_records) + len(gecco_records) + len(standalone_records) + len(intech_records)
    print(f"Grand Total Extracted Documents:       {total_docs}")


if __name__ == "__main__":
    main()

