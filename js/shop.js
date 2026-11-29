/* Interactive tools used by the corresponding shop pages. */
(function prescriptionPreview() {
  const demo = document.querySelector('.vision-demo');
  if (!demo) return;
  const range = demo.querySelector('#examRange');
  const output = demo.querySelector('#examOut');
  const correction = demo.querySelector('#vision-correction');
  const explanation = demo.querySelector('#vision-explanation');
  const stage = demo.querySelector('.vision-stage');
  const views = demo.querySelectorAll('[data-vision-view]');
  const steps = demo.querySelectorAll('[data-power-step]');

  // Example eye with 2.5 D of focusing reserve. The near card is at 40 cm.
  // The pixel scale is illustrative and does not estimate visual acuity.
  function blurAt(power, demand) {
    const focus = power + demand;
    const defocus = Math.max(-focus, focus - 2.5, 0);
    return (defocus * 1.9).toFixed(2) + 'px';
  }
  function paint() {
    const power = range.valueAsNumber;
    const sign = power < 0 ? '−' : power > 0 ? '+' : '';
    output.value = sign + Math.abs(power).toFixed(2) + ' D';
    range.setAttribute('aria-valuetext',output.value.replace('D','dioptres'));
    const residual = correction.checked ? 0 : power;
    stage.style.setProperty('--far-blur',blurAt(residual,0));
    stage.style.setProperty('--near-blur',blurAt(residual,2.5));
    steps[0].disabled = power <= Number(range.min);
    steps[1].disabled = power >= Number(range.max);
    let message = 'At zero power, the distance view and near print are both clear in this example.';
    if (correction.checked) message = 'With the example correction in place, both viewing distances come into focus.';
    else if (power < -2.5) message = 'Distant details soften most. At this stronger minus power, the card at 40 cm also starts to blur.';
    else if (power < 0) message = 'At this minus power, distant details are softer than the print held close.';
    else if (power > 0) message = 'At this plus power, the near print is softer than the distance view.';
    explanation.textContent = message;
  }
  function changePower() {
    correction.checked = false;
    paint();
  }
  for (const step of steps) {
    step.addEventListener('click',()=>{
      if (step.dataset.powerStep==='1') range.stepUp(); else range.stepDown();
      changePower();
    });
  }
  range.addEventListener('input',changePower);
  correction.addEventListener('change',paint);
  for (const button of views) {
    button.addEventListener('click',()=>{
      const chart = button.dataset.visionView==='chart';
      stage.dataset.view = button.dataset.visionView;
      stage.querySelector('.vision-chart').hidden = !chart;
      stage.querySelector('.vision-street').hidden = chart;
      for (const view of views) view.setAttribute('aria-pressed',String(view===button));
    });
  }
  paint();
})();

(function frameShapes() {
  const guide = document.querySelector('.shape-guide');
  if (!guide) return;
  const tabs = [...guide.querySelectorAll('[role="tab"]')];
  const face = guide.querySelector('#face-choice');
  const advice = guide.querySelector('.shape-advice');
  function select(tab, suggestion) {
    for (const item of tabs) {
      const active = item===tab;
      item.setAttribute('aria-selected',String(active));
      item.tabIndex = active ? 0 : -1;
      document.getElementById(item.getAttribute('aria-controls')).classList.toggle('is-active',active);
    }
    if (!suggestion) face.value='';
    advice.textContent = suggestion || '';
  }
  tabs.forEach((tab,index)=>{
    tab.addEventListener('click',()=>select(tab));
    tab.addEventListener('keydown',event=>{
      const next = {ArrowRight:(index+1)%tabs.length,ArrowLeft:(index+tabs.length-1)%tabs.length,
        Home:0,End:tabs.length-1}[event.key];
      if (next===undefined) return;
      event.preventDefault();
      tabs[next].focus();
      select(tabs[next]);
    });
  });
  face.addEventListener('change',()=>{
    const option = face.selectedOptions[0];
    if (option.dataset.frame) select(document.getElementById('frame-'+option.dataset.frame),option.dataset.advice);
    else advice.textContent='';
  });
})();

// Build the phone picker from the same controls used on wider screens.
function topicPicker(group, label, controls, valueOf, onChange) {
  const field = document.createElement('label');
  field.className = 'mobile-picker';
  field.append(label);
  const select = document.createElement('select');
  for (const control of controls) {
    select.add(new Option(control.firstChild.textContent.trim(), valueOf(control)));
  }
  select.addEventListener('change', () => onChange(select.value));
  field.append(select);
  group.prepend(field);
  return select;
}

(function fittingGuide() {
  const menu = document.querySelector('.guide-menu');
  if (!menu) return;
  const links = [...menu.querySelectorAll('a')];
  const panels = links.map(a=>document.getElementById(a.hash.slice(1)));
  const picker = topicPicker(menu, 'Guide topic', links, link => link.hash, hash => { location.hash = hash; });
  function openTopic(scroll) {
    const target = document.getElementById(location.hash.slice(1));
    const active = panels.find(p=>p===target || (target && p.contains(target))) || panels[0];
    picker.value = '#' + active.id;
    panels.forEach((panel,i)=>{
      panel.hidden = panel!==active;
      if (panel===active) links[i].setAttribute('aria-current','true');
      else links[i].removeAttribute('aria-current');
    });
    if (target?.tagName === 'DETAILS') target.open=true;
    if (scroll && target) (target===active ? menu.parentElement : target).scrollIntoView({block:'start',behavior:'instant'});
  }
  addEventListener('hashchange',()=>openTopic(true));
  openTopic(Boolean(location.hash));
})();

(function galleryControls() {
  const gallery = document.getElementById('archiveGrid');
  if (!gallery) return;
  const more = document.getElementById('galleryMore');
  const galleryCount = document.getElementById('archiveCount');
  const filters = [...document.querySelectorAll('.archive__filter')];
  const picker = topicPicker(document.querySelector('.archive__filters'), 'Photo category', filters,
    filter => filter.dataset.filter, value => filters.find(filter => filter.dataset.filter === value).click());
  function countPhotos() {
    const total = gallery.querySelectorAll('.archive__item:not([hidden])').length;
    galleryCount.textContent = total + (total === 1 ? ' photo' : ' photos');
  }
  function expandGallery() {
    gallery.classList.remove('gallery-preview');
    more.hidden = true;
    more.setAttribute('aria-expanded','true');
    countPhotos();
  }
  more.addEventListener('click', () => {
    expandGallery();
    gallery.querySelector('.archive__item:nth-child(9) a')?.focus();
  });
  filters.forEach(filter => filter.addEventListener('click', () => {
    picker.value = filter.dataset.filter;
    expandGallery();
  }));
  countPhotos();
})();

(function lensComparison() {
  const lab = document.getElementById('labStage');
  if (!lab) return;
  const slider = document.getElementById('lens-position');
  const tabs = [...document.querySelectorAll('.lab__tab')];
  const info = document.getElementById('lab-info');
  const descriptions = {
    pol: ['Polarised','Explore how a polarised lens can reduce reflected glare from surfaces such as water and roads.','Driving · Beach · Fishing · Travel'],
    ar: ['Anti-glare','Compare the reflections around the city lights. Anti-reflective coatings reduce reflections on the surfaces of spectacle lenses.','Night driving · Screens · Photographs'],
    blue: ['Blue-cut','Compare the colour of the desk inside the lens. Some blue-light filtering coatings give the view a warmer tint.','Office · Study · Screens']
  };
  function position(x,y) {
    const clamp = value => Math.max(0,Math.min(100,value));
    lab.style.setProperty('--rx',clamp(x)+'%');
    lab.style.setProperty('--ry',clamp(y)+'%');
    slider.value = String(Math.round(clamp(x)));
  }
  function showMode(tab) {
    const mode = tab.dataset.mode;
    const [title, desc, ideal] = descriptions[mode];
    for (const other of tabs) {
      other.setAttribute('aria-selected',String(other===tab));
      other.tabIndex = other === tab ? 0 : -1;
    }
    for (const scene of lab.querySelectorAll('.photo-scene')) {
      scene.hidden = scene.dataset.mode !== mode;
    }
    document.getElementById('labTitle').textContent = title;
    document.getElementById('labDesc').textContent = desc;
    document.getElementById('labIdeal').textContent = ideal;
    info.setAttribute('aria-labelledby',tab.id);
    position(50,50);
  }
  tabs.forEach((tab,index) => {
    tab.addEventListener('click',()=>showMode(tab));
    tab.addEventListener('keydown',event=>{
      const next = {ArrowRight:(index+1)%tabs.length,ArrowLeft:(index+tabs.length-1)%tabs.length,Home:0,End:tabs.length-1}[event.key];
      if (next === undefined) return;
      event.preventDefault();tabs[next].focus();showMode(tabs[next]);
    });
  });
  slider.addEventListener('input',()=>position(Number(slider.value),50));
  function directLens(event) {
    const bounds = lab.getBoundingClientRect();
    position((event.clientX-bounds.left)*100/bounds.width,(event.clientY-bounds.top)*100/bounds.height);
  }
  lab.addEventListener('pointerdown',directLens);
  lab.addEventListener('pointermove',event=>{
    if (event.pointerType==='mouse'||event.buttons===1) directLens(event);
  },{passive:true});
})();
