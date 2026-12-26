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
        self.language=''; self.language_switches=[]; self.nav_links=[]
        self.refresh_targets=[]; self.canonical=''
        self.showcase_topics=[]; self.showcase_studies=[]; self.study_keys=[]; self.steps=[]; self.step_contents=[]
        self.reading_links=[]
        self._step_content=False
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='html':self.language=a.get('lang','').lower()
        if a.get('id'): self.ids.append(a['id'])
        if tag=='h1':self.h1+=1
        if tag=='body':self.campus=a.get('data-layout')=='campus'
        if a.get('data-source'):self.sources.append(a['data-source'].replace('\\','/'))
        if 'publication' in a.get('class','').split():self.publications+=1
        if 'archive-entry' in a.get('class','').split():self.entries+=1
        if a.get('data-nav'):
            self.nav.append(a['data-nav']);self.nav_links.append((a['data-nav'],a.get('href','')))
        if tag=='a' and 'data-language-switch' in a:self.language_switches.append(a)
        if tag=='link' and a.get('rel')=='canonical':self.canonical=a.get('href','')
        if tag=='meta' and a.get('http-equiv','').lower()=='refresh':
            match=re.fullmatch(r'\s*0(?:\.0+)?\s*;\s*url\s*=\s*(.+?)\s*',a.get('content',''),re.I)
            if match:self.refresh_targets.append(match.group(1).strip('\"\''))
        if a.get('data-showcase-topic'):self.showcase_topics.append(a['data-showcase-topic'])
        if a.get('data-showcase-study'):self.showcase_studies.append(a['data-showcase-study'])
        if tag=='a' and 'topic-reading' in a.get('class','').split():self.reading_links.append(a.get('href',''))
        if a.get('data-study-key'):self.study_keys.append(a['data-study-key'])
        if tag=='button' and 'data-step' in a:self.steps.append(a['data-step'])
        if tag=='script' and 'data-step-content' in a:
            self._step_content=True; self.step_contents.append('')
        if tag=='img':self.images.append(a)
        for name in ('href','src'):
            if a.get(name):self.refs.append((tag,name,a[name]))
    def handle_data(self, data):
        if self._step_content:self.step_contents[-1]+=data
    def handle_endtag(self, tag):
        if tag=='script':self._step_content=False

def local_target(root, path, value, base_path='', allow_absolute=False):
    """Resolve a generated URL without depending on the host OS's separators."""
    url=urlsplit(value)
    if (url.scheme or url.netloc) and not allow_absolute:return None
    rel=unquote(url.path)
    if '\\' in rel:raise ValueError(f'backslash in URL {value}')
    if rel.startswith('/'):
        prefix=base_path.rstrip('/')
        if prefix and not (rel==prefix or rel.startswith(prefix+'/')):
            raise ValueError(f'link escapes project prefix: {value}')
        rel=rel[len(prefix):] if prefix else rel
        target=root/rel.lstrip('/')
    elif rel:target=path.parent/rel
    else:target=path
    if rel.endswith('/') or target.is_dir():target=target/'index.html'
    target=target.resolve()
    if not target.is_relative_to(root):raise ValueError(f'link escapes output directory: {value}')
    return target


def verify_bilingual(root, pages, base_path=''):
    """Require both language routes and working switches, including the old CV URL."""
    errors=[]
    routes={'home':'','research':'research/','teaching':'courses/','posts':'posts/','about':'about/'}
    def matches(value, language):
        value=value.lower()
        return value=='zh-cn' if language=='zh-cn' else value=='en' or value.startswith('en-')
    for prefix,language in (('', 'zh-cn'),('en/', 'en')):
        for route in routes.values():
            path=root/prefix/route/'index.html'
            if path not in pages or not pages[path].campus:
                errors.append(f'{path.relative_to(root)}: missing {language} page')
    for path,page in pages.items():
        if not page.campus:continue
        english=path.relative_to(root).parts[0]=='en'
        language='en' if english else 'zh-cn'
        opposite='zh-cn' if english else 'en'
        prefix='en/' if english else ''
        if not matches(page.language,language):
            errors.append(f'{path.relative_to(root)}: expected html lang {language}, got {page.language!r}')
        if any(source.endswith('.en.md')!=english for source in page.sources):
            errors.append(f'{path.relative_to(root)}: content source is in the wrong language route')
        for key,value in page.nav_links:
            try:target=local_target(root,path,value,base_path)
            except ValueError:continue  # The general link check reports malformed URLs.
            if key in routes and target!=root/prefix/routes[key]/'index.html':
                errors.append(f'{path.relative_to(root)}: {key} navigation leaves its language route')
        if len(page.language_switches)!=1:
            errors.append(f'{path.relative_to(root)}: expected one language switch');continue
        switch=page.language_switches[0]
        if switch.get('data-nav') or not matches(switch.get('hreflang',''),opposite):
            errors.append(f'{path.relative_to(root)}: language switch needs opposite hreflang and no navigation ID')
        try:target=local_target(root,path,switch.get('href',''),base_path)
        except ValueError as exc:
            errors.append(f'{path.relative_to(root)}: {exc}');continue
        translated=pages.get(target)
        if not translated or not translated.campus or not matches(translated.language,opposite):
            errors.append(f'{path.relative_to(root)}: language switch does not reach an opposite-language page')
        elif page.sources and translated.sources:
            source_keys=[re.sub(r'\.en\.md$','.md',source) for source in page.sources]
            target_keys=[re.sub(r'\.en\.md$','.md',source) for source in translated.sources]
            if source_keys!=target_keys:
                errors.append(f'{path.relative_to(root)}: language switch reaches a different content page')
    legacy=root/'about/en/index.html'
    destination=root/'en/about/index.html'
    page=pages.get(legacy)
    if not page or page.campus or len(page.refresh_targets)!=1:
        errors.append('about/en/index.html: expected a standalone legacy CV redirect')
    else:
        for value in page.refresh_targets+([page.canonical] if page.canonical else []):
            try:target=local_target(root,legacy,value,base_path,allow_absolute=True)
            except ValueError as exc:
                errors.append(f'about/en/index.html: {exc}');continue
            if target!=destination:
                errors.append('about/en/index.html: legacy CV redirect must reach /en/about/')
            host=urlsplit(value).netloc
            expected_host=urlsplit(pages.get(destination).canonical).netloc if destination in pages else ''
            if host and expected_host and host!=expected_host:
                errors.append('about/en/index.html: legacy CV redirect points to a different host')
    return errors


def verify_showcase(root, pages, repo):
    """Keep the approved research routes complete and retired demo absent."""
    errors=[]
    data=json.loads((repo/'data/research_showcase.json').read_text(encoding='utf-8'))
    topics=[topic['id'] for topic in data['topics']]
    studies=[topic['story'] for topic in data['topics']]
    for prefix in ('','en'):
        language_root=root/prefix
        for path in (language_root/'index.html', language_root/'research/index.html'):
            page=pages.get(path)
            if not page or page.showcase_topics!=topics or page.showcase_studies!=studies:
                errors.append(f'{path.relative_to(root)}: incomplete research topics or illustrated studies')
        recent=[]
        for item in data['topics']:
            path=language_root/item['page'].strip('/')/'index.html'
            if path not in pages:
                errors.append(f'{path.relative_to(root)}: missing research topic {item["id"]}');continue
            links=pages[path].reading_links
            if len(links)!=len(item['papers']) or not all(links):
                errors.append(f'{path.relative_to(root)}: incomplete reading list');continue
            for paper,link in zip(item['papers'],links):
                if paper.get('url') and link!=paper['url']:
                    errors.append(f'{path.relative_to(root)}: incorrect paper URL {link}')
                if paper.get('recent'):recent.append((paper['recent'],link))
        listing=language_root/'research/index.html'
        if listing in pages and pages[listing].reading_links!=[link for _,link in sorted(recent,key=lambda p:p[0])]:
            errors.append(f'{listing.relative_to(root)}: recent publications differ from topic links or order')
        for key,item in data['studies'].items():
            path=language_root/item['page'].strip('/')/'index.html'
            page=pages.get(path)
            if not page or page.study_keys!=[key] or page.steps!=['0','1','2']:
                errors.append(f'{path.relative_to(root)}: missing study controls');continue
            try:
                if len(page.step_contents)!=1:raise ValueError('expected one set of study steps')
                steps=json.loads(page.step_contents[0])
                if len(steps)!=3 or any(not step.get('title') or not step.get('body') for step in steps):
                    raise ValueError('incomplete study steps')
            except (ValueError, TypeError, AttributeError) as exc:
                errors.append(f'{path.relative_to(root)}: invalid study JSON: {exc}')
    retired=('data-text-lab','text-measurement','data-sample','research-preview','preview-strip')
    feature_pages=[root/'index.html',root/'en/index.html']+list((root/'research').rglob('*.html'))+list((root/'en/research').rglob('*.html'))
    feature_assets=list((root/'campus').glob('showcase*'))
    for path in feature_pages+feature_assets:
        if not path.exists():continue  # Required pages are reported above.
        text=path.read_text(encoding='utf-8')
        if any(marker in text for marker in retired):
            errors.append(f'{path.relative_to(root)}: retired preview or text demo remains')
    return errors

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
        if page.nav!=['home','research','teaching','posts','about']:
            errors.append(f'{path.relative_to(root)}: incomplete main navigation')
        sources.extend(page.sources)
        for image in page.images:
            if not image.get('alt'):errors.append(f'{path.relative_to(root)}: missing image description')
            if image.get('data-src'):errors.append(f'{path.relative_to(root)}: image still depends on theme lazyload')
        for tag,name,value in page.refs:
            url=urlsplit(value)
            try:target=local_target(root,path,value,args.base_path)
            except ValueError as exc:
                errors.append(f'{path.relative_to(root)}: {exc}');continue
            if target is None:continue
            checked+=1
            if not target.exists():errors.append(f'{path.relative_to(root)}: missing local file {value}');continue
            if url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                errors.append(f'{path.relative_to(root)}: missing anchor {value}')
    posts=[p for p in (repo/'content/posts').rglob('*.md') if not p.name.startswith('_index.') and is_published(p)]
    expected=[p.relative_to(repo/'content').as_posix() for p in posts]+['about/index.md','about/index.en.md']
    if Counter(sources)!=Counter(expected):
        missing=list((Counter(expected)-Counter(sources)).elements())
        unexpected=list((Counter(sources)-Counter(expected)).elements())
        errors.append(f'Content pages differ: missing {missing}; unexpected {unexpected}')
    for prefix,cv_name,heading in (('', 'index.md', '发表论文'),('en', 'index.en.md', 'Publications')):
        language_root=root/prefix
        research=pages.get(language_root/'research_topics/index.html')
        cv=(repo/'content/about'/cv_name).read_text(encoding='utf-8-sig')
        section=re.search(r'^##[ \t]+'+re.escape(heading)+r'[ \t]*\r?\n(.*?)(?=^##[ \t]+|\Z)',cv,re.M|re.S|re.I)
        if not section:
            errors.append(f'about/{cv_name}: missing publication section')
        else:
            publication_count=len(re.findall(r'(?m)^\[[0-9]+\]',section.group(1)))
            if not research or research.publications!=publication_count:
                errors.append(f'{(language_root/"research_topics/index.html").relative_to(root)}: catalog must include all {publication_count} publications')
        language_posts=[p for p in posts if p.name.endswith('.en.md')==bool(prefix)]
        archive=pages.get(language_root/'posts/index.html')
        if not archive or archive.entries!=len(language_posts):
            errors.append(f'{(language_root/"posts/index.html").relative_to(root)}: archive must include all {len(language_posts)} published source posts')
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
    errors.extend(verify_showcase(root, pages, repo))
    errors.extend(verify_bilingual(root, pages, args.base_path))
    print(json.dumps({'html_pages':len(pages),'content_pages':len(sources),'local_references':checked,'errors':errors},ensure_ascii=False,indent=2))
    raise SystemExit(bool(errors))

if __name__=='__main__':main()
