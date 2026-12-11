const search = document.querySelector('[data-search]');
const cards = [...document.querySelectorAll('[data-card]')];
const count = document.querySelector('[data-result-count]');
const filter = document.querySelector('[data-filter]');
function update() {
  const query = (search?.value || '').trim().toLocaleLowerCase();
  const selected = filter?.value || 'all';
  let visible = 0;
  for (const card of cards) {
    const matches = card.dataset.search?.includes(query) && (selected === 'all' || card.dataset.group === selected);
    card.hidden = !matches;
    if (matches) visible++;
  }
  if (count) count.textContent = `${visible} entries`;
}
search?.addEventListener('input', update);
filter?.addEventListener('change', update);
update();

function revealQuestAnchor() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target || !target.closest('.timeline')) return;
  for (let parent=target.parentElement; parent; parent=parent.parentElement) {
    if (parent.tagName === 'DETAILS') parent.open = true;
  }
  target.scrollIntoView();
}
window.addEventListener('hashchange', revealQuestAnchor);
revealQuestAnchor();
