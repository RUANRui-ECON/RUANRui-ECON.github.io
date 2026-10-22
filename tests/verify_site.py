"""Verify the generated campus website using only the Python standard library."""
import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from datetime import datetime, timezone
import json
import re

def is_published(path, now=None):
    """Match Hugo's ordinary YAML draft and publishDate/date precedence."""
    text=path.read_text(encoding='utf-8-sig')
    front=text.split('---',2)[1] if text.startswith('---') else ''
    def field(name):
        match=re.search(r'(?mi)^'+name+r':\s*([^\n]+)',front)
        return match.group(1).split('#',1)[0].strip().strip('\"\'') if match else ''
    if field('draft').lower()=='true':return False
    value=field('publishdate') or field('date')
    if value:
        try:
            stamp=datetime.fromisoformat(value.replace('Z','+00:00'))
            if stamp.tzinfo is None:stamp=stamp.replace(tzinfo=timezone.utc)
            if stamp>(now or datetime.now(timezone.utc)):return False
        except ValueError:pass
    return True

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.refs=[]; self.ids=[]; self.sources=[]; self.images=[]; self.h1=0; self.campus=False
        self.publications=0; self.entries=0; self.nav=[]
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.append(a['id'])
        if tag=='h1':self.h1+=1
        if tag=='body':self.campus=a.get('data-layout')=='campus'
        if a.get('data-source'):self.sources.append(a['data-source'].replace('\\','/'))
        if 'publication' in a.get('class','').split():self.publications+=1
        if 'archive-entry' in a.get('class','').split():self.entries+=1
        if a.get('data-nav'):self.nav.append(a['data-nav'])
        if tag=='img':self.images.append(a)
        for name in ('href','src'):
            if a.get(name):self.refs.append((tag,name,a[name]))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',required=True)
    ap.add_argument('--base-path',default='')
    ap.add_argument('--source-baseline')
    ap.add_argument('--section',default='all')
    args=ap.parse_args()
    root=Path(args.root).resolve(); repo=Path(__file__).resolve().parents[1]
    errors=[];checked=0; sources=[]
    pages={p:Page(p.read_text(encoding='utf-8')) for p in root.rglob('*.html')}
    if not pages:raise SystemExit('No generated HTML found')
    home=pages.get(root/'index.html')
    if not home or not home.campus:raise SystemExit('FAIL: home is not the selected campus layout')
    for path,page in pages.items():
        if not page.campus:continue  # Hugo may emit redirects as tiny standalone pages.
        if page.h1!=1:errors.append(f'{path.relative_to(root)}: expected one main heading, got {page.h1}')
        if len(page.ids)!=len(set(page.ids)):errors.append(f'{path.relative_to(root)}: duplicate IDs')
        if set(page.nav)!={'home','research','teaching','posts','about'} or len(page.nav)!=5:
            errors.append(f'{path.relative_to(root)}: incomplete main navigation')
        sources.extend(page.sources)
        for image in page.images:
            if not image.get('alt'):errors.append(f'{path.relative_to(root)}: missing image description')
            if image.get('data-src'):errors.append(f'{path.relative_to(root)}: image still depends on theme lazyload')
        for tag,name,value in page.refs:
            url=urlsplit(value)
            if url.scheme or url.netloc:continue
            rel=unquote(url.path)
            if '\\' in rel:
                errors.append(f'{path.relative_to(root)}: backslash in URL {value}');continue
            if rel.startswith('/'):
                prefix=args.base_path.rstrip('/')
                if prefix and not (rel==prefix or rel.startswith(prefix+'/')):
                    errors.append(f'{path.relative_to(root)}: link escapes project prefix: {value}');continue
                rel=rel[len(prefix):] if prefix else rel
                target=root/rel.lstrip('/')
            elif rel:target=path.parent/rel
            else:target=path
            if target.is_dir():target=target/'index.html'
            target=target.resolve();checked+=1
            if not target.exists():errors.append(f'{path.relative_to(root)}: missing local file {value}');continue
            if url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                errors.append(f'{path.relative_to(root)}: missing anchor {value}')
    posts=[p for p in (repo/'content/posts').rglob('*.md') if is_published(p)]
    expected=[p.relative_to(repo/'content').as_posix() for p in posts]+['about/index.md']
    if Counter(sources)!=Counter(expected):errors.append(f'Content pages differ: expected {len(expected)}, got {len(sources)}')
    research=pages.get(root/'research_topics/index.html')
    cv=(repo/'content/about/index.md').read_text(encoding='utf-8-sig')
    bibliography=cv.split('## 发表论文',1)[1].split('## 工作论文',1)[0]
    publication_count=len(re.findall(r'(?m)^\[[0-9]+\]',bibliography))
    if not research or research.publications!=publication_count:errors.append(f'Research catalog must include all {publication_count} publications')
    archive=pages.get(root/'posts/index.html')
    if not archive or archive.entries!=len(posts):errors.append(f'Article archive must include all {len(posts)} published source posts')
    for css in root.rglob('*.css'):
        for _,value in re.findall(r'url\(([\"\']?)([^)\"\']+)\1\)',css.read_text(encoding='utf-8')):
            parsed=urlsplit(value)
            if parsed.scheme or parsed.netloc or not parsed.path:continue
            target=css.parent/unquote(parsed.path)
            if not target.exists():errors.append(f'{css.relative_to(root)}: missing CSS asset {value}')
            checked+=1
    if args.source_baseline:
        baseline=json.loads(Path(args.source_baseline).read_text(encoding='utf-8'))
        for name,digest in baseline.items():
            if sha256((repo/name).read_bytes()).hexdigest()!=digest:errors.append(f'Original content changed: {name}')
    print(json.dumps({'html_pages':len(pages),'content_pages':len(sources),'local_references':checked,'errors':errors},ensure_ascii=False,indent=2))
    raise SystemExit(bool(errors))

if __name__=='__main__':main()
