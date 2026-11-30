/* The catalogue, frame pages and virtual fitting room share the same saved models. */
(function shortlist() {
  const tools = document.querySelector('[data-model-keys]');
  if (!tools) return;
  const keys = tools.dataset.modelKeys.split(' ');
  const prefix = 'optical-planet:shortlist:';
  const saves = [...document.querySelectorAll('[data-save]')];
  const names = new Map(saves.map(button => [button.dataset.save,button.dataset.title]));
  const panel = document.getElementById('shortlist');
  let storage;
  for (const name of ['localStorage','sessionStorage']) {
    try {
      const candidate = window[name];
      candidate.setItem(prefix+'test','1');
      candidate.removeItem(prefix+'test');
      storage = candidate;
      break;
    } catch { /* Some browsers allow only per-tab storage. */ }
  }
  if (!storage) {
    if (panel) document.getElementById('shortlist-empty').textContent =
      'Enable browser storage to save frames on this device.';
    return;
  }
  tools.hidden = false;

  function refresh() {
    const saved = keys.filter(key=>storage.getItem(prefix+key)==='1');
    for (const count of document.querySelectorAll('[data-saved-count]')) count.textContent = saved.length;
    for (const button of saves) {
      const active = saved.includes(button.dataset.save);
      button.hidden = false;
      button.setAttribute('aria-pressed',String(active));
      button.title = (active ? 'Remove ' : 'Save ') + button.dataset.title +
        (active ? ' from shortlist' : ' to shortlist');
      button.setAttribute('aria-label', button.title);
      const caption = button.querySelector('span');
      if (caption) caption.textContent = active ? 'Saved' : 'Save frame';
    }
    if (!panel) return;
    for (const cell of panel.querySelectorAll('[data-compare]')) cell.hidden = !saved.includes(cell.dataset.compare);
    panel.querySelector('.comparison-scroll').hidden = !saved.length;
    document.getElementById('shortlist-empty').hidden = Boolean(saved.length);
    const enquiry = document.getElementById('shortlist-enquiry');
    enquiry.hidden = !saved.length;
    if (saved.length) {
      const message = 'Hello Optical Planet, could I try these frames in your Jodhpur store?\n\n' +
        saved.map(key=>'• '+names.get(key)).join('\n') + '\n\nPlease let me know which are available.';
      const url = new URL(enquiry.href);
      url.searchParams.set('text',message);
      enquiry.href = url.href;
    }
  }
  for (const button of saves) {
    button.addEventListener('click',()=>{
      const key = prefix+button.dataset.save;
      if (storage.getItem(key)==='1') storage.removeItem(key);
      else storage.setItem(key,'1');
      refresh();
      if (button.getAttribute('aria-pressed')==='true' && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
        button.querySelector('.bookmark').animate([
          {transform:'scale(.82)'},{transform:'scale(1.18) rotate(-7deg)',offset:.48},{transform:'none'}
        ],{duration:320,easing:'ease-out'});
      }
    });
  }
  panel?.addEventListener('click',event=>{
    const remove = event.target.closest('[data-remove]');
    if (!remove) return;
    const buttons = [...panel.querySelectorAll('[data-remove]')].filter(el=>!el.closest('td').hidden);
    const next = buttons[buttons.indexOf(remove)+1] || buttons[buttons.indexOf(remove)-1];
    storage.removeItem(prefix+remove.dataset.remove);
    refresh();
    (next || document.querySelector('[aria-controls="shortlist"]')).focus();
  });
  window.addEventListener('storage',refresh);
  window.addEventListener('pageshow',refresh);
  document.getElementById('try-frame')?.addEventListener('change',refresh);
  refresh();
})();
