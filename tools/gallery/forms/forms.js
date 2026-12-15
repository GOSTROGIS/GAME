const forms = document.querySelector('#forms');
const search = document.querySelector('#find');
const roster = document.querySelector('#roster');
const entries = [...forms.children].map(card => ({
  card, text: card.querySelector('footer div').textContent.toLocaleLowerCase()
}));
function filter() {
  const query = search.value.trim().toLocaleLowerCase();
  let any = false;
  for (const {card,text} of entries) {
    card.hidden = (!!roster.value && card.dataset.roster !== roster.value) || !text.includes(query);
    if (!card.hidden) any = true;
  }
  document.querySelector('#empty').hidden = any;
}
const entry = new URLSearchParams(location.search).get('entry');
const selected = entries.find(({card}) => card.dataset.key === entry);
if (selected) search.value = selected.card.querySelector('h2').textContent;
search.addEventListener('input',filter);
roster.addEventListener('change',filter);
filter();

const dialog = document.querySelector('#model-dialog');
const status = dialog.querySelector('[role=status]');
const stage = dialog.querySelector('.model-stage');
const controls = dialog.querySelectorAll('[data-camera]');
let job, rotate;
dialog.addEventListener('close', () => {
  job?.abort();
  rotate = undefined;
});
dialog.querySelector('[data-close]').onclick = () => dialog.close();
for (const button of controls) button.onclick = () => rotate?.(button.dataset.camera);
forms.addEventListener('click', async event => {
  const button = event.target.closest('button');
  if (!button) return;
  const card = button.closest('article');
  const file = card.querySelector('[data-model-file]');
  const art = card.querySelector('img');
  const study = dialog.querySelector('img');
  study.src = art.src;
  study.alt = art.alt;
  dialog.querySelector('h2').textContent = card.querySelector('h2').textContent;
  dialog.querySelector('[data-yard-link]').href = card.dataset.yard;
  dialog.querySelector('[data-download]').href = file.href;
  for (const c of controls) c.disabled = true;
  const controller = job = new AbortController();
  status.textContent = 'Loading 3D model…';
  dialog.showModal();
  try {
    const {showModel} = await import('./viewer.js');
    controller.signal.throwIfAborted();
    const camera = await showModel(stage, {
      key: card.dataset.key, beast: card.dataset.beast === '1',
      url: file.href, bytes: Number(file.dataset.bytes), sha256: file.dataset.sha256
    }, controller.signal);
    if (controller.signal.aborted) return;
    rotate = camera;
    for (const c of controls) c.disabled = false;
    status.textContent = 'Drag to orbit. Scroll or pinch to zoom.';
  } catch {
    if (!controller.signal.aborted) status.textContent = '3D preview unavailable. The GLB is linked below.';
  }
});
