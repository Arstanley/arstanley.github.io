#!/usr/bin/env python3
"""Build the static website using only the Python standard library."""
import json
from datetime import datetime
from hashlib import sha256
from html import escape
from pathlib import Path
from string import Template
from textwrap import indent

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
PUBLICATIONS = json.loads((DATA / 'publications.json').read_text())
NEWS = sorted(json.loads((DATA / 'news.json').read_text()), key=lambda n: n['date'], reverse=True)
SCHOLAR = 'https://scholar.google.com/citations?user=iAFaIbQAAAAJ&hl=en'


def asset_url(path):
    version = sha256((ROOT / path).read_bytes()).hexdigest()[:12]
    return f'{path}?v={version}'


def research_interests():
    groups = json.loads((DATA / 'research_interests.json').read_text())
    papers = {p['id']: p for p in PUBLICATIONS}
    sections = []
    for group in groups:
        topics = []
        for topic in group['topics']:
            links = []
            for reference in topic['papers']:
                paper = papers[reference['id']]
                label = reference['label']
                description = f"{label}: {paper['title']}"
                links.append(
                    f'<a href="{escape(paper["url"], quote=True)}" '
                    f'title="{escape(paper["title"], quote=True)}" '
                    f'aria-label="{escape(description, quote=True)}">'
                    f'<span>{escape(label)}</span><span aria-hidden="true">↗</span></a>'
                )
            paper_links = indent('\n'.join(links), '        ')
            topics.append(
                '    <li>\n'
                f'      <p class="interest-topic-title">{escape(topic["title"])}</p>\n'
                f'      <div class="interest-papers">\n{paper_links}\n      </div>\n'
                '    </li>'
            )
        heading_id = escape(group['id'], quote=True)
        topic_rows = '\n'.join(topics)
        sections.append(
            f'<section class="interest-group" aria-labelledby="{heading_id}">\n'
            f'  <h3 id="{heading_id}">{escape(group["title"])}</h3>\n'
            f'  <ul class="interest-topics" role="list">\n{topic_rows}\n  </ul>\n'
            f'</section>'
        )
    return '\n'.join(sections)


def anchor(url, text, css=''):
    return f'<a href="{escape(url, quote=True)}" class="{css}">{escape(text)}</a>'


def publication(p):
    authors = ', '.join('<strong>Bo Ni</strong>' if a == 'Bo Ni' else escape(a) for a in p['authors'])
    if len(p['authors']) > 10:
        first = p['authors'][:4]
        preview = ', '.join('<strong>Bo Ni</strong>' if a == 'Bo Ni' else escape(a) for a in first)
        if 'Bo Ni' not in first:
            preview += ', …, <strong>Bo Ni</strong>'
        authors = f'<details class="authors"><summary>{preview}, et al.</summary><p>{authors}</p></details>'
    else:
        authors = f'<p class="authors">{authors}</p>'
    links = {'Paper': p['url'], **p.get('links', {})}
    actions = ' '.join(anchor(url, '[' + ('arxiv' if name == 'Preprint' else name.lower()) + ']', 'paper-link') for name, url in links.items())
    note = f'<p class="paper-note">{escape(p["note"])}</p>' if p.get('note') else ''
    search = escape(' '.join([p['title'], p.get('label', ''), p.get('aliases', ''), *p['authors'], p['venue'], str(p['year'])]), quote=True)
    heading = 'h3'
    label = p.get('label', p['venue'].removeprefix('Findings of ')).removesuffix(f" {p['year']}")
    return f'''<article class="publication" id="{p['id']}" data-type="{p['type']}" data-year="{p['year']}" data-search="{search}">
    <{heading}>{anchor(p['url'], p['title'])}</{heading}>
    {authors}<div class="paper-meta"><span class="badge">{escape(label)}</span><span>{p['year']}</span></div>
    {note}<div class="paper-actions">{actions}</div></article>'''


def timeline(entries):
    rows = []
    for n in entries:
        date = datetime.strptime(n['date'], '%Y-%m').strftime('%b %Y') if len(n['date']) > 4 else n['date']
        rows.append(f'<li><time datetime="{n["date"]}">{date}</time><div>{n["html"]}</div></li>')
    return '<ol class="timeline">' + '\n'.join(rows) + '</ol>'


def page(name, title, description, body):
    nav = ''.join(anchor(file, label, 'active' if file == name else '').replace('class="active"', 'class="active" aria-current="page"') for file, label in [('index.html', 'Home'), ('publications.html', 'Publications'), ('news.html', 'News'), ('headshot.html', 'Headshot')])
    template = Template((ROOT / 'templates' / 'layout.html').read_text())
    output = template.substitute(title=escape(title), description=escape(description, quote=True), nav=nav, body=body, scholar=escape(SCHOLAR, quote=True), stylesheet=escape(asset_url('css/site.css'), quote=True))
    (ROOT / name).write_text(output)


def main():
    selected = ''.join(publication(next(p for p in PUBLICATIONS if p['id'] == id)) for id in ['pearl', 'prompt2skill', 'trustworthy-rag', 'cascading-updates', 'grasper'])
    home = Template((ROOT / 'templates' / 'home.html').read_text()).substitute(
        selected=selected,
        interests=indent(research_interests(), '    '),
        news=timeline(NEWS[:6]),
        scholar=escape(SCHOLAR, quote=True),
        telescopic_script=escape(asset_url('js/telescopic.js'), quote=True),
    )
    page('index.html', 'Bo Ni · Vanderbilt University', 'Bo Ni is a PhD candidate at Vanderbilt University researching trustworthy AI, personalized generation, and graph machine learning.', home)
    ordered = sorted(PUBLICATIONS, key=lambda p: p.get('date', str(p['year'])), reverse=True)
    sections = []
    for year in sorted({p['year'] for p in ordered}, reverse=True):
        rows = ''.join(publication(p) for p in ordered if p['year'] == year)
        sections.append(f'<section class="publication-year" aria-labelledby="year-{year}"><h2 id="year-{year}">{year}</h2><div>{rows}</div></section>')
    years = ''.join(f'<option value="{year}">{year}</option>' for year in sorted({p['year'] for p in ordered}, reverse=True))
    pubs = f'''<div class="page-heading"><h1>Publications</h1><p>Work on trustworthy AI, personalized generation, and learning on graphs.</p>{anchor(SCHOLAR, 'Google Scholar')}</div>
    <div class="publication-tools" hidden><label class="search-label">Search publications<input type="search" id="paper-search" placeholder="Title, author, or venue…"></label>
    <label>Publication type<select id="paper-type"><option value="all">All types</option><option>Conference</option><option>Journal</option><option>Preprint</option><option>Workshop</option></select></label>
    <label>Year<select id="paper-year"><option value="all">All years</option>{years}</select></label><button id="reset-filters" type="button">Reset</button></div>
    <p id="paper-count" class="results-count" role="status" aria-live="polite">{len(PUBLICATIONS)} publications</p>
    <div id="publication-list">{''.join(sections)}</div><p id="no-results" hidden>No publications match your search. Try another title, author, or venue.</p>
    <script src="{escape(asset_url('js/publications.js'), quote=True)}" defer></script>'''
    page('publications.html', 'Publications · Bo Ni', 'Publications and preprints by Bo Ni, with paper links and research resources.', pubs)
    sections = []
    for year in sorted({n['date'][:4] for n in NEWS}, reverse=True):
        sections.append(f'<section class="news-year"><h2>{year}</h2>{timeline([n for n in NEWS if n["date"].startswith(year)])}</section>')
    page('news.html', 'News · Bo Ni', 'Publication updates, conference attendance, and research news from Bo Ni.', '<div class="page-heading"><h1>News</h1></div>' + ''.join(sections))
    headshot = (ROOT / 'templates' / 'headshot.html').read_text()
    page('headshot.html', 'Headshot · Bo Ni', 'Headshot of Bo Ni, a PhD candidate at Vanderbilt University.', headshot)
    # Preserve the old public URL while removing outdated copied recruiting claims.
    page('openings.html', 'Research opportunities · Bo Ni', 'Learn about research opportunities in Vanderbilt’s Network and Data Science Lab.', '<div class="page-heading"><h1>Research opportunities</h1><p>For current opportunities in the NDS Lab at Vanderbilt, visit <a href="https://tylersnetwork.github.io/openings.html">Professor Tyler Derr’s openings page</a>.</p></div>')
    print(f'Built 5 pages with {len(PUBLICATIONS)} publications and {len(NEWS)} news entries.')


if __name__ == '__main__':
    main()
