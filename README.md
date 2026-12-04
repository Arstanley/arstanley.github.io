# Bo Ni’s personal website

A responsive static academic website hosted on GitHub Pages. No package install or framework is required. Pages include all content before JavaScript runs; JavaScript enhances publication filtering and the expandable research and biography paragraphs.

## Edit and build

- `data/publications.json`: publication titles, ordered author lists, year, type, venue, paper URL, optional resource links and verification sources.
- `data/news.json`: news entries with month (`YYYY-MM`) or year (`YYYY`) and HTML text. Use a year alone when the month is unverified.
- `data/research_interests.json`: research areas and subtopics, with representative paper IDs from `data/publications.json` and concise link labels. Paper URLs and accessible link descriptions are generated from the publication records.
- `templates/home.html`: biography and homepage structure.
- `templates/headshot.html`: dedicated headshot page; the photo is stored in `images/bo-ni-headshot.jpeg`.
- `templates/layout.html`: shared metadata, navigation, and footer.
- `css/site.css`: responsive styling.

Run `./update_site.sh` (or `python3 scripts/build_site.py`) after editing content or templates. Commit the generated root HTML alongside the sources; GitHub Pages serves those HTML files directly.

Preview with `python3 -m http.server 8000` and open `http://localhost:8000`. The files in `jemdocs/`, `old_jemdocs/`, and the old `jemdoc.css` are legacy references and are no longer used by the build.

## Publication update sources — October 7, 2026

Google Scholar profile: https://scholar.google.com/citations?user=iAFaIbQAAAAJ&hl=en. Scholar returned HTTP 403 to automated access during this update, so completeness against the profile could not be confirmed. Updates were checked against primary paper records and author-maintained lists:

- ACL Anthology: https://aclanthology.org/people/bo-ni/unverified/ (published titles, author order, ACL/EACL venues).
- CSUR DOI: https://doi.org/10.1145/3837074. Publisher-supplied Crossmark metadata confirms online publication on September 4, 2026: https://crossmark.crossref.org/dialog?doi=10.1145%2F3837074. The print date is later, so the news says “published online.” The journal author list follows the journal record, which differs from the earlier arXiv version.
- arXiv records linked individually in `data/publications.json`, including the September PEARL, Prompt2Skill, and video/audio preprints, August GNN unification paper, and April PAT paper.
- NDS Lab: https://nds-vu.github.io/publications/ and https://nds-vu.github.io/news (figure-captioning survey and KDD acceptance).
- Advisor’s publications: https://tylersnetwork.github.io/publications.html (ACM AI Leadership Summit venue and EPD equal contribution).
- ACL 2026: https://2026.aclweb.org/ confirms San Diego, July 2–7, 2026; attendance was supplied by Bo.
- Bo’s existing CV: `CV_Public.pdf` (older publications and the single-author CIKM PhD symposium paper).

The previous augmentation preprint (`2410.16882`) is now listed once under its published SaVe-TAG title at KDD 2026. The topology retrieval preprint is similarly listed once under its CIKM publication. Historical news retains the titles used when those preprints first appeared. Unverified acceptance rates were omitted from new entries. Existing CV PDFs were preserved.
