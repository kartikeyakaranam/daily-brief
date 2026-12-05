const sectionsNode = document.querySelector('#sections');
const dateNode = document.querySelector('#edition-date');
const statusNode = document.querySelector('#edition-status');
const archiveNode = document.querySelector('#archive');
const names = ['India', 'World', 'Technology', 'Business'];

function readableDate(iso) {
  return new Intl.DateTimeFormat('en-IN', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Asia/Kolkata' }).format(new Date(`${iso}T12:00:00+05:30`));
}

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function render(edition) {
  sectionsNode.replaceChildren();
  const dayParts = new Intl.DateTimeFormat('en-GB', { year: 'numeric', month: '2-digit', day: '2-digit', timeZone: 'Asia/Kolkata' }).formatToParts(new Date());
  const part = type => dayParts.find(item => item.type === type).value;
  const today = `${part('year')}-${part('month')}-${part('day')}`;
  dateNode.textContent = `EDITION · ${readableDate(edition.date).toUpperCase()}`;
  statusNode.textContent = edition.date === today ? 'Today’s reading list' : 'Latest available edition';
  for (const name of names) {
    const stories = edition.sections[name] || [];
    if (!stories.length) continue;
    const section = element('section', 'news-section');
    section.id = name.toLowerCase();
    const heading = element('div', 'section-heading');
    heading.append(element('h2', '', name), element('span', '', `${String(stories.length).padStart(2, '0')} STORIES`));
    section.append(heading);
    stories.forEach((story, index) => {
      const item = element('article', 'story');
      item.append(element('span', 'story-number', String(index + 1).padStart(2, '0')));
      const body = element('div', 'story-body');
      const title = element('h3');
      const link = element('a', '', story.title);
      try { if (new URL(story.url).protocol === 'https:') link.href = story.url; } catch (_) { /* Skip malformed links. */ }
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      title.append(link);
      body.append(title);
      if (story.summary) body.append(element('p', 'summary', story.summary));
      body.append(element('div', 'story-meta', `${story.source}  ·  Read original ↗`));
      item.append(body);
      section.append(item);
    });
    sectionsNode.append(section);
  }
}

fetch('data/editions.json', { cache: 'no-store' })
  .then(response => { if (!response.ok) throw new Error('Edition unavailable'); return response.json(); })
  .then(data => {
    const editions = data.editions || [];
    if (!editions.length) {
      sectionsNode.replaceChildren(element('p', 'loading', 'The first edition is being prepared. Please check back after the first publication.'));
      archiveNode.disabled = true;
      return;
    }
    editions.forEach((edition, index) => {
      const option = document.createElement('option');
      option.value = String(index);
      option.textContent = readableDate(edition.date);
      archiveNode.append(option);
    });
    archiveNode.addEventListener('change', () => render(editions[Number(archiveNode.value)]));
    render(editions[0]);
  })
  .catch(() => sectionsNode.replaceChildren(element('p', 'loading', 'We could not load the edition right now. Please try again shortly.')));
