import html
import json
import re
from pathlib import Path

INPUT_JSON_PATH = Path("../data/record.json")
HEADER_HTML_PATH = Path("../source/html/header.html")
FOOTER_HTML_PATH = Path("../source/html/footer.html")
OUTPUT_HTML_PATH = Path("../publications.html")
SITE_BASE_URL = "https://jaesik.info"

NAVBAR_HTML = """<nav class="navbar navbar-expand-lg bg-secondary fixed-top text-uppercase" id="mainNav">
\t<div class="container">
\t\t<a class="navbar-brand" href="https://jaesik.info">Jaesik Park</a>
\t\t<button class="navbar-toggler font-weight-bold bg-primary text-white" type="button" data-bs-toggle="collapse" data-bs-target="#navbarResponsive" aria-controls="navbarResponsive" aria-expanded="false" aria-label="Toggle navigation">
\t\t\tMenu
\t\t\t<i class="fas fa-bars"></i>
\t\t</button>
\t<div class="collapse navbar-collapse" id="navbarResponsive">
\t\t\t<ul class="navbar-nav ms-auto">
\t\t\t\t<li class="nav-item mx-0 mx-lg-1"><a class="nav-link py-3 px-0 px-lg-3" href="https://jaesik.info"></a></li>
\t\t\t\t<li class="nav-item mx-0 mx-lg-1"><a class="nav-link active py-3 px-0 px-lg-3" href="https://jaesik.info/publications">Publications</a></li>
\t\t\t\t<li class="nav-item mx-0 mx-lg-1"><a class="nav-link py-3 px-0 px-lg-3" href="https://jaesik.info/lab">Lab</a></li>
\t\t\t\t<li class="nav-item mx-0 mx-lg-1"><a class="nav-link py-3 px-0 px-lg-3" href="https://jaesik.info/contact">Contact</a></li>
\t\t\t</ul>
\t\t</div>
\t</div>
</nav>
"""

TAG_LABELS = {
    "3DRecon": "3D Reconstruction",
    "Perception": "Perception",
    "Generation": "Generation",
    "Efficiency": "Efficiency",
    "Robotics": "Robotics",
    "Others": "Others",
}


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", str(text or "")).strip()


def infer_keywords(item: dict) -> list[str]:
    for key in ("keywords", "tags", "category"):
        val = item.get(key)
        if isinstance(val, list) and val:
            return [str(v).strip() for v in val]
        if isinstance(val, str) and val.strip():
            return [v.strip() for v in val.split(",")]

    title_text = strip_html(item.get("title", "")).lower()
    venue_text = strip_html(item.get("venue", "")).lower()
    full_text = f"{title_text} {venue_text}"
    tags = []

    if re.search(
        r"\b(multiview|multi-view|3dgs|gaussian|splatting|nerf|radiance|slam|registration|reconstruction|depth|surface|mesh|voxel|calibration|lidar|point cloud|stereo|3d|4d|articulated|upsampling|completion|texture|light field|shading|scene-flow|view synthesis)\b",
        title_text,
    ):
        tags.append("3DRecon")

    if re.search(
        r"\b(reinforcement learning|understanding|feature|segmentation|detection|transformer|perception|vlm|vqa|spatial|amodal|bounding box|correspondence|pose|gaze|assembly|brick|order|panoptic|saliency|pedestrian|debiased|classifier|representation|orientation|recognition)\b",
        title_text,
    ):
        tags.append("Perception")

    if re.search(
        r"\b(generation|generative|diffusion|gan|world model|editing|editability|drag|synthesis|flow|video|painting|tactile|completion|distillation|consistency model)\b",
        title_text,
    ):
        tags.append("Generation")

    if re.search(
        r"\b(compression|pruning|concise|convnet|fast|high-speed|low-powered|gpu|diet|binary|1% compute|minimal|compact|sparse|budget-aware|efficient|accelerated)\b",
        title_text,
    ):
        tags.append("Efficiency")

    if re.search(
        r"\b(grasping|slam|calibration|lidar|registration|planner|robot|robotics|icra|corl|iros|ral|rss|tof|sensor|sensors|navigation)\b",
        full_text,
    ):
        tags.append("Robotics")

    return tags if tags else ["Others"]


def format_authors(authors) -> str:
    if isinstance(authors, list):
        if len(authors) > 2:
            author_str = ", ".join(authors[:-1]) + ", and " + authors[-1]
        elif len(authors) == 2:
            author_str = f"{authors[0]} and {authors[1]}"
        elif len(authors) == 1:
            author_str = authors[0]
        else:
            author_str = ""
    else:
        author_str = str(authors or "")

    escaped = html.escape(author_str)
    return re.sub(r"(Jaesik Park\*?†?)", r"<b>\1</b>", escaped)


def get_bibtex_key(item: dict, year: str) -> str:
    if item.get("bibtex"):
        m = re.search(r"@\w+\s*\{\s*([^,\s]+)\s*,", str(item["bibtex"]))
        if m:
            return m.group(1)

    title_clean = strip_html(item.get("title", ""))
    venue_clean = strip_html(item.get("venue", ""))
    authors = item.get("author", [])

    first_author = strip_html(authors[0]).split()[-1] if authors else "Park"
    first_author = re.sub(r"[^A-Za-z0-9]", "", first_author)
    first_word = re.sub(r"[^A-Za-z0-9]", "", title_clean.split()[0]) if title_clean else "Paper"
    venue_match = re.search(r"\(([^)]+)\)", venue_clean)
    venue_short = re.sub(r"[^A-Za-z0-9]", "", venue_match.group(1)) if venue_match else "arXiv"
    return f"{first_author}_{first_word}_{venue_short}_{year}"


def generate_bibtex(item: dict, year: str, cite_key: str | None = None) -> str:
    if item.get("bibtex"):
        return str(item["bibtex"])

    pub_type = str(item.get("type", "conference")).lower()
    title_clean = strip_html(item.get("title", ""))
    venue_clean = strip_html(item.get("venue", ""))
    authors = item.get("author", [])
    cite_key = cite_key or get_bibtex_key(item, year)

    clean_authors = [re.sub(r"[*†]", "", strip_html(a)).strip() for a in authors]
    author_field = " and ".join(clean_authors)

    lines = []
    if pub_type in ("journal", "arxiv"):
        lines.append(f"@article{{{cite_key},")
        lines.append(f"  Title={{{title_clean}}},")
        lines.append(f"  Author={{{author_field}}},")
        lines.append(f"  Journal={{{venue_clean}}},")
    else:
        lines.append(f"@inproceedings{{{cite_key},")
        lines.append(f"  Title={{{title_clean}}},")
        lines.append(f"  Author={{{author_field}}},")
        lines.append(f"  Booktitle={{Proceedings of the {venue_clean}}},")

    if item.get("volume"):
        lines.append(f"  Volume={{{item['volume']}}},")
    if item.get("number"):
        lines.append(f"  Number={{{item['number']}}},")
    if item.get("pages"):
        lines.append(f"  Pages={{{item['pages']}}},")

    lines.append(f"  Year={{{year}}}")
    lines.append("}")
    return "\n".join(lines)


def build_keyword_badges_html(tags: list[str]) -> str:
    badges = []
    for tag in tags:
        label = TAG_LABELS.get(tag, tag)
        safe_tag = html.escape(tag)
        badges.append(
            f'<span class="badge rounded-pill pastel-tag-{safe_tag} me-1" style="cursor:pointer;" '
            f'data-filter-trigger="{safe_tag}">{html.escape(label)}</span>'
        )
    return f'<div class="mt-1 mb-1">{" ".join(badges)}</div>'


def build_links_html(item: dict, bib_id: str) -> str:
    parts = []

    github_html = item.get("github")
    if github_html:
        parts.append(f'<div class="mb-2">{github_html}</div>')

    link_specs = [
        ("web", "Project Page"),
        ("web_inplace", "Project Page"),
        ("pdf", "Paper"),
        ("supp", "Supplement"),
        ("code", "Code"),
        ("data", "Data"),
        ("video", "Video"),
        ("tutorial", "Tutorial"),
    ]

    btns = []
    for key, label in link_specs:
        url = item.get(key)
        if url:
            url_str = str(url).strip()
            if key == "web_inplace" and not url_str.startswith("http"):
                url_str = f"{SITE_BASE_URL}/{url_str.lstrip('/')}"
            btns.append(
                f'<a class="btn btn-outline-secondary btn-sm" href="{html.escape(url_str)}" target="_blank">{label}</a>'
            )

    btns.append(
        f'<a class="btn btn-outline-secondary btn-sm" data-bs-toggle="collapse" href="#{bib_id}" role="button" aria-expanded="false">BibTeX</a>'
    )
    parts.append(" ".join(btns))
    return "\n".join(parts)


def bake_publications_html(
    json_path: Path = INPUT_JSON_PATH,
    output_path: Path = OUTPUT_HTML_PATH,
    header_path: Path = HEADER_HTML_PATH,
    footer_path: Path = FOOTER_HTML_PATH,
):
    if not json_path.exists():
        raise FileNotFoundError(f"Cannot find the JSON file: {json_path.resolve()}")

    header_html = header_path.read_text(encoding="utf-8")
    footer_html = footer_path.read_text(encoding="utf-8")

    minimal_style = """    <style>
      html, body {
        max-width: 100%;
        overflow-x: hidden;
      }
      .pub-card pre {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.35rem;
        padding: 0.75rem;
        white-space: pre-wrap;
        word-break: break-word;
      }
      /* 1. Pastel Coral Pink - 3DRecon */
      .pastel-tag-3DRecon {
        background-color: #f6b8b0;
        color: #6e2c26;
        border: 1px solid #e69f96;
      }
      /* 2. Pastel Sky Blue - Perception */
      .pastel-tag-Perception {
        background-color: #b5cde0;
        color: #1e435e;
        border: 1px solid #9ab9d1;
      }
      /* 3. Pastel Mint Green - Generation */
      .pastel-tag-Generation {
        background-color: #c8e8c8;
        color: #235229;
        border: 1px solid #acd6ac;
      }
      /* 4. Pastel Lavender - Efficiency */
      .pastel-tag-Efficiency {
        background-color: #d8c8e8;
        color: #442b5e;
        border: 1px solid #c1add6;
      }
      /* 5. Pastel Peach - Robotics */
      .pastel-tag-Robotics {
        background-color: #f8d39c;
        color: #6b440e;
        border: 1px solid #e8be7e;
      }
      /* 6. Pastel Cream Yellow - Others */
      .pastel-tag-Others {
        background-color: #fbf7c4;
        color: #5c5614;
        border: 1px solid #ebe49d;
      }
      .pub-filter-btn {
        font-weight: 600;
      }
      .pub-filter-btn.active {
        box-shadow: 0 0 0 0.2rem #2c3e50;
        font-weight: 700;
      }
      @media (max-width: 991.98px) {
        #pub-filter-bar {
          width: 100%;
          max-width: 100%;
        }
        #pub-filter-bar > div {
          max-width: 100% !important;
          width: 100%;
        }
        .pub-card h4,
        .pub-card p {
          overflow-wrap: anywhere;
          word-break: break-word;
        }
      }
    </style>
</head>"""

    if "</head>" in header_html:
        header_html = header_html.replace("</head>", minimal_style, 1)

    with json_path.open("r", encoding="utf-8") as f:
        raw_data = json.load(f)

    sorted_years = sorted(
        raw_data.keys(),
        key=lambda y: int(y) if str(y).isdigit() else -1,
        reverse=True,
    )

    counts = {
        "all": 0,
        "3DRecon": 0,
        "Perception": 0,
        "Generation": 0,
        "Efficiency": 0,
        "Robotics": 0,
        "Others": 0,
    }
    year_sections_html = []
    seen_bib_ids: dict[str, int] = {}

    for year in sorted_years:
        year_obj = raw_data.get(year)
        if not isinstance(year_obj, dict):
            continue

        papers = year_obj.get("papers", [])
        intl_papers = [p for p in papers if p.get("language", "international") == "international"]
        if not intl_papers:
            continue

        cards_html = []
        for item in intl_papers:
            cite_key = get_bibtex_key(item, str(year))
            safe_key = re.sub(r"[^A-Za-z0-9_-]", "_", cite_key)
            base_bib_id = f"bibtex-item-{safe_key}"
            dup_count = seen_bib_ids.get(base_bib_id, 0) + 1
            seen_bib_ids[base_bib_id] = dup_count
            bib_id = base_bib_id if dup_count == 1 else f"{base_bib_id}_{dup_count}"

            tags = infer_keywords(item)

            counts["all"] += 1
            for t in tags:
                if t in counts:
                    counts[t] += 1

            raw_title = str(item.get("title", ""))
            title = html.escape(raw_title)
            authors_html = format_authors(item.get("author", []))
            venue_html = str(item.get("venue", ""))
            year_suffix = "" if str(year) in strip_html(venue_html) else f", {html.escape(str(year))}"
            comment = str(item.get("comment", "")).strip()
            comment_br = f"\n          <br>{comment}" if comment else ""

            img_src = str(item.get("image", "")).strip()
            if img_src:
                thumb_html = (
                    f'<img src="{html.escape(img_src)}" '
                    f'class="img-fluid rounded float-center img-thumbnail shadow mb-3" loading="lazy">'
                )
            else:
                thumb_html = ""

            kw_badges_html = build_keyword_badges_html(tags)
            links_html = build_links_html(item, bib_id)
            bibtex_text = generate_bibtex(item, str(year), cite_key=cite_key)
            bibtex_html = (
                f'<div id="{bib_id}" class="collapse mt-2 text-start">'
                f"<pre>{html.escape(bibtex_text)}</pre></div>"
            )

            author_plain = ", ".join(item.get("author", [])) if isinstance(item.get("author"), list) else str(item.get("author", ""))
            search_blob = html.escape(strip_html(f"{raw_title} {author_plain} {venue_html} {year}").lower())

            tag_attr = html.escape(" ".join(tags))
            card = (
                f'\n        <div class="col-lg-4 col-md-6 pub-card text-center mb-4" data-tags="{tag_attr}" data-search="{search_blob}">'
                f"\n          {thumb_html}"
                f'\n          <h4 class="em-tight">{title}</h4>'
                f'\n          <p class="text-muted mb-1">{authors_html}. <em>{venue_html}{year_suffix}</em>{comment_br}</p>'
                f"\n          {kw_badges_html}"
                f"\n          <div>{links_html}</div>"
                f"\n          {bibtex_html}"
                f"\n        </div>"
            )
            cards_html.append(card)

        year_block = (
            f'\n    <div class="pub-year-block mb-4">'
            f'\n      <h2>{html.escape(str(year))}</h2>'
            f'\n      <div class="row gx-5 gy-5">'
            f"{''.join(cards_html)}"
            f"\n      </div>"
            f'\n      <hr class="my-5">'
            f"\n    </div>"
        )
        year_sections_html.append(year_block)

    filter_script = r"""
<!-- GitHub Buttons JS -->
<script async defer src="https://buttons.github.io/buttons.js"></script>

<!-- Keyword & Search Visibility Filter Script -->
<script>
  document.addEventListener("DOMContentLoaded", function () {
    const filterBtns = document.querySelectorAll(".pub-filter-btn");
    const searchInput = document.getElementById("pub-search-input");
    const pubCards = document.querySelectorAll(".pub-card");
    const yearBlocks = document.querySelectorAll(".pub-year-block");
    const noResultsMsg = document.getElementById("pub-no-results");

    let activeTag = "all";
    let searchQuery = "";

    function setActiveTag(tag) {
      activeTag = tag;
      filterBtns.forEach(function (b) {
        if (b.getAttribute("data-filter") === tag) {
          b.classList.add("active");
        } else {
          b.classList.remove("active");
        }
      });
      updateVisibility();
    }

    function updateVisibility() {
      let totalVisible = 0;

      pubCards.forEach(function (card) {
        const tags = (card.getAttribute("data-tags") || "").split(/\s+/);
        const searchText = card.getAttribute("data-search") || "";

        const matchesTag = (activeTag === "all" || tags.includes(activeTag));
        const matchesSearch = (!searchQuery || searchText.includes(searchQuery));

        if (matchesTag && matchesSearch) {
          card.style.display = "";
          totalVisible++;
        } else {
          card.style.display = "none";
        }
      });

      yearBlocks.forEach(function (block) {
        const hasVisible = Array.from(block.querySelectorAll(".pub-card"))
          .some(function (c) { return c.style.display !== "none"; });
        block.style.display = hasVisible ? "" : "none";
      });

      if (noResultsMsg) {
        noResultsMsg.style.display = totalVisible === 0 ? "block" : "none";
      }
    }

    filterBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        setActiveTag(this.getAttribute("data-filter"));
      });
    });

    document.addEventListener("click", function (e) {
      const trigger = e.target.closest("[data-filter-trigger]");
      if (trigger) {
        setActiveTag(trigger.getAttribute("data-filter-trigger"));
      }
    });

    if (searchInput) {
      searchInput.addEventListener("input", function () {
        searchQuery = this.value.trim().toLowerCase();
        updateVisibility();
      });
    }
  });
</script>
</body>"""

    if "</body>" in footer_html:
        footer_html = footer_html.replace("</body>", filter_script, 1)

    body_template = """
__NAVBAR__

<!-- Original Header Section -->
<header class="bg-primary text-white" style="padding-top: 8.5rem; padding-bottom: 2.25rem;">
  <div class="container">
    <div class="row align-items-center">
      <div class="col-md-8">
        <h1 class="text-uppercase mt-3">Publications</h1>
      </div>
      <div class="col-md-4 text-md-end mt-3 mt-md-0">
        <a class="btn btn-secondary" href="https://scholar.google.com/citations?user=_3q6KBIAAAAJ&hl=en" target="_blank">Google Scholar</a>
        <a class="btn btn-secondary" href="http://dblp.uni-trier.de/pers/hd/p/Park:Jaesik" target="_blank">DBLP</a>
      </div>
    </div>

    <!-- Keyword Filter Buttons (Custom Pastel Palette) & Search Box -->
    <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mt-4" id="pub-filter-bar">
      <div class="flex-wrap" role="group" aria-label="Publication Keyword Filter">
        <button type="button" class="btn btn-light btn-sm pub-filter-btn active me-1 mb-1" data-filter="all">All (__COUNT_ALL__)</button>
        <button type="button" class="btn btn-sm pub-filter-btn pastel-tag-3DRecon me-1 mb-1" data-filter="3DRecon">3D Reconstruction (__COUNT_3DRECON__)</button>
        <button type="button" class="btn btn-sm pub-filter-btn pastel-tag-Perception me-1 mb-1" data-filter="Perception">Perception (__COUNT_PERCEPTION__)</button>
        <button type="button" class="btn btn-sm pub-filter-btn pastel-tag-Generation me-1 mb-1" data-filter="Generation">Generation (__COUNT_GENERATION__)</button>
        <button type="button" class="btn btn-sm pub-filter-btn pastel-tag-Efficiency me-1 mb-1" data-filter="Efficiency">Efficiency (__COUNT_EFFICIENCY__)</button>
        <button type="button" class="btn btn-sm pub-filter-btn pastel-tag-Robotics me-1 mb-1" data-filter="Robotics">Robotics (__COUNT_ROBOTICS__)</button>
        <button type="button" class="btn btn-sm pub-filter-btn pastel-tag-Others me-1 mb-1" data-filter="Others">Others (__COUNT_OTHERS__)</button>
      </div>
      <div class="flex-grow-1" style="max-width: 400px;">
        <input type="search" id="pub-search-input" class="form-control" placeholder="Search by title, author, or venue..." aria-label="Search publications">
      </div>
    </div>
  </div>
</header>

<!-- Main Content Container -->
<div class="container mt-5">
  <div id="publications-container">
__YEAR_SECTIONS__
  </div>
  <div id="pub-no-results" class="text-center text-muted my-5" style="display: none;">
    <p class="lead">No matching publications found.</p>
  </div>
</div>
"""

    body_content = (
        body_template
        .replace("__NAVBAR__", NAVBAR_HTML)
        .replace("__COUNT_ALL__", str(counts["all"]))
        .replace("__COUNT_3DRECON__", str(counts["3DRecon"]))
        .replace("__COUNT_PERCEPTION__", str(counts["Perception"]))
        .replace("__COUNT_GENERATION__", str(counts["Generation"]))
        .replace("__COUNT_EFFICIENCY__", str(counts["Efficiency"]))
        .replace("__COUNT_ROBOTICS__", str(counts["Robotics"]))
        .replace("__COUNT_OTHERS__", str(counts["Others"]))
        .replace("__YEAR_SECTIONS__", "".join(year_sections_html))
    )

    final_html = header_html + body_content + footer_html
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_html, encoding="utf-8")
    print(f"Successfully baked {counts['all']} international publications into {output_path}")
    print(
        f" - 3DRecon: {counts['3DRecon']} | Perception: {counts['Perception']} | "
        f"Generation: {counts['Generation']} | Efficiency: {counts['Efficiency']} | "
        f"Robotics: {counts['Robotics']} | Others: {counts['Others']}"
    )


if __name__ == "__main__":
    bake_publications_html(INPUT_JSON_PATH, OUTPUT_HTML_PATH)