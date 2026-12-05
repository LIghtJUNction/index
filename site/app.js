'use strict';
const $ = (id) => document.getElementById(id);
const grid = $('projects');
const projects = Array.from(grid.children, (card) => ({
  card,
  name: card.querySelector('h3').textContent,
  language: card.dataset.language,
  stars: Number(card.dataset.stars),
  updated: card.dataset.updated,
  searchText: card.dataset.search.toLowerCase(),
  fork: card.hasAttribute('data-fork'),
}));

function render() {
  const query = $('search').value.trim().toLowerCase();
  const language = $('language').value;
  const includeForks = $('forks').checked;
  const sort = $('sort').value;
  projects.sort((a, b) => (sort === 'stars' ? b.stars - a.stars
    : sort === 'updated' ? b.updated.localeCompare(a.updated) : 0) || a.name.localeCompare(b.name));

  let visibleCount = 0;
  for (const project of projects) {
    const visible = (includeForks || !project.fork)
      && (!language || project.language === language) && project.searchText.includes(query);
    project.card.hidden = !visible;
    if (visible) visibleCount++;
  }
  grid.replaceChildren(...projects.map((project) => project.card));
  $('count').textContent = String(visibleCount).padStart(2, '0');
  $('status').textContent = visibleCount ? '' : 'No matching projects. Try a different search or filter.';
}

['search', 'language', 'sort', 'forks'].forEach((id) => $(id).addEventListener('input', render));
$('controls').hidden = false;
render();
