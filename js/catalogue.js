/* The same shortlist controls appear on the catalogue and individual frame pages. */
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
  refresh();
})();

(function modelPhotos() {
  const viewer = document.querySelector('.model-viewer');
  if (!viewer) return;
  const figure = viewer.querySelector('.model-visual');
  const from = new URLSearchParams(location.hash.slice(1)).get('browse');
  if (from) {
    const filters = new URLSearchParams(from);
    const back = document.querySelector('[data-back-results]');
    const url = new URL(back.href);
    // The base always comes from the catalogue link, even for a shared frame URL.
    filters.set('frame', document.querySelector('[data-save]').dataset.save);
    url.hash = filters.toString();
    back.href = url.href;
    back.textContent = '← Back to results';
    const crumb = document.querySelector('.model-page .crumbs a:last-of-type');
    crumb.href = url.href;
    crumb.textContent = 'Your results';
  }
  const photo = figure.querySelector('img');
  const front = {url:photo.src,alt:photo.alt,
    width:Number(photo.getAttribute('width')),height:Number(photo.getAttribute('height'))};
  const angles = [...viewer.querySelectorAll('[data-photo-file]')];
  const toggle = viewer.querySelector('.loupe-toggle');
  const loupe = viewer.querySelector('.loupe-layer');
  const help = viewer.querySelector('#loupe-help');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const touch = matchMedia('(pointer: coarse)');
  let x=.5, y=.5;
  let request=0;
  let entrance;
  viewer.querySelector('.model-photo-tools').hidden = false;

  function position(horizontal,vertical) {
    x = Math.max(0,Math.min(1,horizontal));
    y = Math.max(0,Math.min(1,vertical));
    figure.style.setProperty('--lx',x*100+'%');
    figure.style.setProperty('--ly',y*100+'%');
  }
  function setMagnifier(open) {
    position(.5,.5);
    loupe.hidden = !open;
    toggle.setAttribute('aria-pressed',String(open));
    if (open) {
      figure.tabIndex = 0;
      help.textContent = touch.matches ? 'Tap a detail to enlarge it. Tap Magnify again to close.' :
        'Move the pointer or use the arrow keys to inspect the photo. Esc closes the magnifier.';
    } else {
      figure.removeAttribute('tabindex');
      help.textContent = '';
    }
    figure.style.setProperty('--loupe-image','url("'+photo.src+'")');
  }
  toggle.addEventListener('click',()=>setMagnifier(loupe.hidden));
  function point(event) {
    if (loupe.hidden) return;
    const rect = figure.getBoundingClientRect();
    position((event.clientX-rect.left)/rect.width,(event.clientY-rect.top)/rect.height);
  }
  figure.addEventListener('pointerdown',event=>{
    if (loupe.hidden) return;
    figure.focus({preventScroll:true});
    point(event);
  });
  figure.addEventListener('pointermove',event=>{
    if (event.pointerType!=='touch' || event.buttons) point(event);
  },{passive:true});
  viewer.addEventListener('keydown',event=>{
    if (loupe.hidden) return;
    if (event.key==='Escape') {
      setMagnifier(false);
      toggle.focus();
      return;
    }
    const delta = {ArrowLeft:[-.07,0],ArrowRight:[.07,0],ArrowUp:[0,-.07],ArrowDown:[0,.07]}[event.key];
    if (delta) {event.preventDefault();position(x+delta[0],y+delta[1]);}
  });
  for (const button of angles) button.addEventListener('click',async ()=>{
    const ticket = ++request;
    if (button.getAttribute('aria-pressed')==='true') return;
    const url = new URL(button.dataset.photoFile,front.url).href;
    const buffer = new Image();
    buffer.src = url;
    try { await buffer.decode(); } catch {
      if (ticket===request) help.textContent = 'This photo could not load. Select the view to try again.';
      return;
    }
    if (ticket!==request) return;
    photo.src = url;
    photo.alt = button.dataset.photoAlt || front.alt;
    photo.width = Number(button.dataset.width) || front.width;
    photo.height = Number(button.dataset.height) || front.height;
    angles.forEach(item=>item.setAttribute('aria-pressed',String(item===button)));
    setMagnifier(!loupe.hidden);
    entrance?.cancel();
    if (!reduced.matches && photo.animate) entrance = photo.animate([
      {opacity:.45,transform:'translateX(7px) scale(.98)'},{opacity:1,transform:'none'}
    ],{duration:270,easing:'ease-out'});
  });
  reduced.addEventListener('change',()=>{if (reduced.matches) entrance?.cancel();});
})();

(function catalogue() {
  const grid = document.querySelector('.catalogue-grid');
  if (!grid) return;
  for (const image of grid.querySelectorAll('.angle-preview img')) {
    const ready = ()=>image.parentElement.classList.add('has-photo');
    if (image.complete && image.naturalWidth) ready();
    else image.addEventListener('load',ready,{once:true});
  }
  const normalise = text => text.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const cards = [...grid.children].map(el => {
    const link = el.querySelector('a');
    const name = normalise(el.querySelector('h3').textContent);
    const shape = normalise(el.dataset.shape);
    const category = el.dataset.kind === 'Sun' ? 'sun sunglasses' : 'optical prescription power specs eyeglasses spectacles';
    const colour = normalise(el.querySelector('.frame-meta').textContent);
    return {
      el, link, key:el.querySelector('[data-save]').dataset.save,
      size:el.dataset.size ? el.dataset.size.split(',').map(Number) : null,
      searchable:[name, name.replaceAll(' ', ''), shape, shape.replaceAll(' ', ''), colour, category].join(' ')
    };
  });
  const categories = [...document.querySelectorAll('[data-filter-kind]')];
  const shape = document.getElementById('frame-shape');
  const count = document.getElementById('frame-count');
  const empty = document.getElementById('empty-models');
  const query = document.getElementById('frame-query');
  const reset = document.querySelector('.reset-filters');
  const missing = document.getElementById('missing-frame');
  const toolButtons = [...document.querySelectorAll('.tool-toggle')];
  const sizeResult = document.getElementById('size-result');
  const form = document.querySelector('.size-form');
  const fields = [...form.querySelectorAll('input')];
  const figure = document.querySelector('.fit-figure');
  const motion = matchMedia('(prefers-reduced-motion: no-preference)');
  const gridAnimations = new Set();
  const tolerances = [2,2,5];
  let kind = 'All';
  let tool = '';
  let size = null;
  document.querySelector('.catalogue-tools').hidden = false;

  function score(measured) {
    if (!size) return 0;
    if (!measured) return Infinity;
    const differences = measured.map((value,i)=>Math.abs(size[i]-value)/tolerances[i]);
    return differences.some(value=>value>1) ? Infinity : differences.reduce((sum,n)=>sum+n,0);
  }
  function update() {
    for (const button of toolButtons) {
      const id = button.getAttribute('aria-controls');
      button.setAttribute('aria-expanded',String(tool===id));
      document.getElementById(id).hidden = tool!==id;
    }
    const ranked = cards.map(card=>({...card,distance:score(card.size)}));
    if (size) ranked.sort((a,b)=>a.distance-b.distance);
    let total = 0;
    const words = normalise(query.value).split(' ').filter(Boolean);
    const filters = filterParams();
    const modelHash = filters.size ? new URLSearchParams({browse:filters.toString()}).toString() : '';
    for (const {el,link,searchable,size:measured,distance} of ranked) {
      el.hidden = !Number.isFinite(distance) || (kind!=='All' && el.dataset.kind!==kind) ||
        (shape.value && el.dataset.shape!==shape.value) || !words.every(word=>searchable.includes(word));
      link.hash = modelHash;
      if (!el.hidden) total++;
      let label = el.querySelector('.size-match');
      if (size && Number.isFinite(distance)) {
        if (!label) {
          label = document.createElement('small');
          label.className = 'size-match';
          el.querySelector('.frame-caption').append(label);
        }
        label.textContent = (distance===0 ? 'Exact' : 'Similar') + ' · ' + measured.join(' / ') + ' mm';
      } else label?.remove();
    }
    // Preserve DOM and keyboard order when returning from a model detail page.
    if (ranked.some((card,i)=>grid.children[i]!==card.el)) grid.append(...ranked.map(card=>card.el));
    categories.forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.filterKind===kind)));
    sizeResult.hidden = !size;
    if (size) sizeResult.querySelector('span').textContent = 'Matching ' + size.join(' / ') + ' mm';
    const result = filters.size ? total + ' of ' + cards.length + ' frames' : cards.length + ' frames';
    if (count.textContent !== result) count.textContent = result;
    reset.hidden = !filters.size;
    empty.hidden = total>0;
    if (!total) {
      const term = query.value.trim();
      empty.querySelector('p').textContent = term ? 'No frames match “' + term + '” with these filters.' :
        size ? 'No measured frames match this size and your current filters.' : 'No frames match this combination.';
      const url = new URL(missing.href);
      url.searchParams.set('text', term ? 'Hello Optical Planet, I’m looking for “' + term + '”. Could you help me find a frame?' :
        'Hello Optical Planet, could you help me find a frame in your Basni shop?');
      missing.href = url.href;
    }
  }

  function stopGridMotion() {
    gridAnimations.forEach(animation=>animation.cancel());
    gridAnimations.clear();
  }
  motion.addEventListener('change',stopGridMotion);
  function filterParams() {
    const params = new URLSearchParams();
    if (kind!=='All') params.set('type',kind);
    if (shape.value) params.set('shape',shape.value);
    if (size) params.set('size',size.join('-'));
    if (query.value.trim()) params.set('q',query.value.trim());
    return params;
  }
  function apply(animateGrid=false) {
    stopGridMotion();
    const before = new Map();
    const animate = animateGrid && motion.matches && typeof grid.animate==='function';
    if (animate) {
      for (const {el} of cards) if (!el.hidden) before.set(el,el.getBoundingClientRect());
    }
    const params = filterParams();
    if (tool) {
      if (params.size) params.set('tool',tool);
      else params.set(tool,'');
    }
    const url = new URL(location.href);
    url.hash = params.toString().replace(/^(shortlist|size-finder)=$/,'$1');
    history.replaceState(null,'',url.href);
    update();
    if (!animate) return;
    for (const {el} of cards) {
      if (el.hidden) continue;
      const after = el.getBoundingClientRect();
      if (after.bottom<0 || after.top>innerHeight) continue;
      const old = before.get(el);
      const dx = old ? old.left-after.left : 0;
      const dy = old ? old.top-after.top : 14;
      if (old && Math.abs(dx)+Math.abs(dy)<1) continue;
      // Keep distant rows local when a large filter or size panel collapses.
      const from = Math.abs(dx)+Math.abs(dy)<360 ? [dx,dy] : [0,14];
      const animation = el.animate([
        {transform:'translate('+from[0]+'px,'+from[1]+'px)',opacity:old ? 0.9 : 0.45},
        {transform:'none',opacity:1}
      ],{duration:300,easing:'cubic-bezier(.18,.76,.25,1)'});
      gridAnimations.add(animation);
      animation.finished.then(()=>gridAnimations.delete(animation),()=>gridAnimations.delete(animation));
    }
  }
  function readLocation() {
    const params = new URLSearchParams(location.hash.slice(1));
    query.value = (params.get('q') || '').slice(0,query.maxLength);
    kind = categories.some(b=>b.dataset.filterKind===params.get('type')) ? params.get('type') : 'All';
    shape.value = params.get('shape') || '';
    if (shape.selectedIndex<0) shape.value='';
    tool = toolButtons.map(b=>b.getAttribute('aria-controls')).find(id=>params.has(id)||params.get('tool')===id) || '';
    const raw = params.get('size') || '';
    size = /^([1-9]\d?)-([1-9]\d?)-([1-9]\d{0,2})$/.test(raw) ? raw.split('-').map(Number) : null;
    fields.forEach((field,i)=>{field.value = size ? size[i] : '';});
    update();
  }

  const captions = {
    lens:'Lens width · across one lens',
    bridge:'Bridge width · between the lenses',
    temple:'Temple length · from hinge to tip'
  };
  form.addEventListener('focusin',event=>{
    if (!fields.includes(event.target)) return;
    const name = event.target.name;
    const side = name==='temple';
    figure.dataset.measure = name;
    figure.querySelector('.front-view').hidden = side;
    figure.querySelector('.temple-view').hidden = !side;
    document.getElementById('diagram-view').textContent = side ? 'Temple view' : 'Front view';
    document.getElementById('diagram-caption').textContent = captions[name];
  });
  form.addEventListener('paste',event=>{
    if (!fields.includes(event.target)) return;
    const triple = event.clipboardData?.getData('text').trim().match(/^([1-9]\d?)[\s□▢x×–—/-]+([1-9]\d?)[\s□▢x×–—/-]+([1-9]\d{0,2})$/i);
    if (!triple) return;
    event.preventDefault();
    fields.forEach((field,i)=>{field.value=triple[i+1];});
  });
  form.addEventListener('submit',event=>{
    event.preventDefault();
    size = fields.map(field=>Number(field.value));
    tool = '';
    apply(true);
    sizeResult.focus();
  });
  for (const button of toolButtons) button.addEventListener('click',()=>{
    const id = button.getAttribute('aria-controls');
    tool = tool===id ? '' : id;
    apply();
    if (tool) document.getElementById(tool).scrollIntoView({block:'start',behavior:'instant'});
  });
  categories.forEach(button=>button.addEventListener('click',()=>{kind=button.dataset.filterKind;apply(true);}));
  shape.addEventListener('change',()=>apply(true));
  query.addEventListener('input',()=>apply());
  function clearSize() {
    size=null;
    form.reset();
  }
  sizeResult.querySelector('button').addEventListener('click',()=>{
    clearSize();apply(true);toolButtons[0].focus();
  });
  function resetFilters() {
    kind='All';shape.value='';query.value='';clearSize();apply(true);query.focus();
  }
  empty.querySelector('button').addEventListener('click',resetFilters);
  reset.addEventListener('click',resetFilters);
  function restoreResults() {
    readLocation();
    const key = new URLSearchParams(location.hash.slice(1)).get('frame');
    const card = key && cards.find(item=>item.key===key && !item.el.hidden);
    if (card) {
      card.link.focus({preventScroll:true});
      card.link.scrollIntoView({block:'center',behavior:'instant'});
    }
  }
  document.querySelector('.catalogue-filters').hidden = false;
  window.addEventListener('hashchange',restoreResults);
  window.addEventListener('pageshow',event=>{ if (event.persisted) readLocation(); });
  restoreResults();
})();
