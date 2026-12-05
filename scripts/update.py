"""Fetch public repositories and build a dependency-free static index."""
import argparse
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def fetch_repositories(owner, request=None):
    request = request or request_json
    repos = []
    page = 1
    while True:
        batch = request(f'https://api.github.com/users/{owner}/repos?type=owner&sort=full_name&per_page=100&page={page}')
        if not isinstance(batch, list):
            raise ValueError('GitHub returned an invalid repository list')
        repos.extend(batch)
        if len(batch) < 100:
            return repos
        page += 1


def request_json(url):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'github-project-index'}
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if token:
        headers['Authorization'] = f'Bearer {token}'
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def normalize(repos, owner):
    result = []
    for repo in repos:
        if repo.get('private') or repo['owner']['login'].lower() != owner.lower():
            continue
        result.append({
            'name': repo['name'],
            'url': f"https://github.com/{owner}/{repo['name']}",
            'description': repo.get('description') or '',
            'language': repo.get('language') or 'Other',
            'stars': repo['stargazers_count'],
            'fork': repo['fork'],
            'archived': repo['archived'],
            'updated': repo.get('pushed_at') or repo['updated_at'],
            'topics': sorted(repo.get('topics', [])),
        })
    return sorted(result, key=lambda repo: repo['name'].lower())


def refresh(owner):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}', owner):
        raise ValueError('Invalid GitHub username')
    repos = normalize(fetch_repositories(owner), owner)
    if not repos:
        raise ValueError('Empty repository list; preserving the previous snapshot')
    target = ROOT / 'site/projects.json'
    previous = json.loads(target.read_text()) if target.exists() else {}
    if previous.get('owner') == owner and previous.get('projects') == repos:
        print(f'No changes ({len(repos)} public repositories)')
        return
    payload = {'owner': owner, 'synced_at': datetime.now(timezone.utc).isoformat(), 'projects': repos}
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n')
    temporary.replace(target)
    print(f'Updated {len(repos)} public repositories')


def render_card(project):
    name = escape(project['name'])
    url = project['url']
    if not re.fullmatch(r'https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9_.-]+', url):
        raise ValueError(f"Invalid public repository URL for {project['name']}")
    language = escape(project['language'])
    description = escape(project['description'] or 'No description provided.')
    topics = project['topics']
    search_text = escape(' '.join((project['name'], project['description'], *topics)))
    topic_badges = ''.join(f'<span class="topic">{escape(topic)}</span>' for topic in topics[:3])
    updated = escape(project['updated'])
    date = escape(project['updated'][:10])
    fork = ' data-fork hidden' if project['fork'] else ''
    labels = ('Fork · ' if project['fork'] else '') + ('Archived · ' if project['archived'] else '')
    stars = project['stars']
    return f'''<article class="card" data-language="{language}" data-stars="{stars}" data-updated="{updated}" data-search="{search_text}"{fork}>
  <div class="card-top"><span class="language">{language}</span><span class="stars">☆ {stars:,}</span></div>
  <h3><a href="{url}">{name}</a></h3>
  <p class="description">{description}</p>
  <div class="topics">{topic_badges}</div>
  <div class="card-bottom">{labels}Last push <time datetime="{date}">{date}</time></div>
</article>'''


def build():
    source = ROOT / 'site'
    data = json.loads((source / 'projects.json').read_text())
    projects = data['projects']
    if not projects:
        raise ValueError('Cannot publish an empty index')
    projects = sorted(projects, key=lambda project: (-project['stars'], project['name'].lower()))
    visible_count = sum(not project['fork'] for project in projects)
    languages = sorted({project['language'] for project in projects})
    stars = sum(project['stars'] for project in projects)
    project_label = 'project' if visible_count == 1 else 'projects'
    language_label = 'language' if len(languages) == 1 else 'languages'
    star_label = 'star' if stars == 1 else 'stars'
    stats = (f'{visible_count} original {project_label} / {len(languages)} {language_label}'
             f' / {stars:,} {star_label} (including forks)')
    cards = '\n'.join(map(render_card, projects))
    options = ''.join(f'<option value="{escape(language)}">{escape(language)}</option>'
                      for language in languages)
    page = (source / 'index.html').read_text(encoding='utf-8')
    page = (page.replace('<!-- PROJECT_COUNT -->', f'{visible_count:02}')
                .replace('<!-- PROJECT_STATS -->', stats)
                .replace('<!-- SYNC_DATE -->', escape(data['synced_at'][:10]))
                .replace('<!-- LANGUAGE_OPTIONS -->', options)
                .replace('<!-- PROJECT_CARDS -->', cards))
    output = ROOT / 'dist'
    output.mkdir(exist_ok=True)
    (output / 'index.html').write_text(page, encoding='utf-8')
    for name in ('style.css', 'app.js', 'projects.json'):
        shutil.copyfile(source / name, output / name)
    (output / '.nojekyll').touch()
    print(f'Built {len(projects)} projects into dist/')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--owner', default='LIghtJUNction')
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    if args.refresh:
        refresh(args.owner)
    build()
