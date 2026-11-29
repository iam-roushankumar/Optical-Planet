(() => {
  'use strict';

  const cover = document.querySelector('.cover');
  const stage = cover.querySelector('.display-case');
  const product = document.querySelector('#cover-product');
  const count = document.querySelector('#look-count');
  const name = document.querySelector('#look-name');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  const looks = JSON.parse(document.getElementById('featured-frames').textContent);
  let current = 0;
  let wanted = 0;
  let change = 0;
  let moving;
  const cache = new Map();
  const playback = stage.querySelector('.look-playback');
  const caption = stage.querySelector('.look-caption');
  const progress = stage.querySelector('.look-progress');
  const reflection = stage.querySelector('.frame-reflection');
  const frameInterval = 4500;
  let playing = !reduce.matches;
  let visible = !('IntersectionObserver' in window);
  let timer;
  let progressMotion;
  let reflectionMotion;
  let touch;

  function canRotate() {
    return playing && visible && !document.hidden && !touch;
  }
  function schedule() {
    clearTimeout(timer);
    progressMotion?.cancel();
    if (!canRotate()) return;
    timer = setTimeout(() => changeFrame(1, true), frameInterval);
    if (!reduce.matches && progress.animate) {
      progressMotion = progress.animate([{transform:'scaleX(0)'},{transform:'scaleX(1)'}],
        {duration:frameInterval,easing:'linear',fill:'forwards'});
    }
  }
  function sweep(delay=0) {
    reflectionMotion?.cancel();
    if (reduce.matches || document.hidden || !reflection.animate) return;
    reflection.style.maskImage = 'url("'+product.src+'")';
    reflectionMotion = reflection.animate([
      {backgroundPosition:'100% 50%',opacity:0},
      {opacity:.7,offset:.27},
      {backgroundPosition:'0% 50%',opacity:0}
    ],{duration:850,delay,easing:'ease-in-out'});
  }
  function setPlaying(value) {
    playing = value;
    const label = value ? 'Pause slideshow' : 'Play slideshow';
    playback.dataset.playing = String(value);
    playback.setAttribute('aria-label', label);
    playback.title = label;
    caption.setAttribute('aria-live', value ? 'off' : 'polite');
    schedule();
  }
  playback.addEventListener('click', () => setPlaying(!playing));
  stage.addEventListener('focusin', event => {
    if (event.target !== playback && event.target.matches(':focus-visible')) setPlaying(false);
  });
  document.addEventListener('visibilitychange', schedule);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      schedule();
    }).observe(stage);
  }
  setPlaying(playing);
  product.decode().then(()=>{if (change===0) sweep(500);}).catch(()=>{});
  stage.addEventListener('pointerenter',event=>{
    if (fine.matches && event.pointerType==='mouse') sweep();
  });

  function load(look) {
    if (!cache.has(look.src)) {
      const image = new Image();
      image.src = look.src;
      cache.set(look.src, image.decode().catch(error => {
        cache.delete(look.src);
        throw error;
      }));
    }
    return cache.get(look.src);
  }

  async function changeFrame(step, automatic = false) {
    clearTimeout(timer);
    wanted = (wanted + step + looks.length) % looks.length;
    const next = wanted;
    const ticket = ++change;
    reflectionMotion?.cancel();
    const look = looks[next];
    try { await load(look); } catch {
      if (ticket === change) { wanted = current; schedule(); }
      return;
    }
    if (ticket !== change) return;
    if (current === next || (automatic && !canRotate())) {
      wanted = current;
      schedule();
      return;
    }
    moving?.cancel();
    if (!reduce.matches && product.animate) {
      const previous = product.cloneNode();
      previous.removeAttribute('id');
      previous.alt = '';
      previous.setAttribute('aria-hidden','true');
      previous.className = 'outgoing';
      product.parentElement.append(previous);
      const leave = previous.animate([
        {opacity: 1, transform: 'none'},
        {opacity: 0, transform: 'translateX(' + (-step * 10) + '%) rotate(' + (-step * 6) + 'deg) scale(.92)'}
      ], {duration: 310, easing: 'ease-in', fill:'both'});
      leave.finished.finally(() => previous.remove()).catch(() => {});
    }
    current = next;
    product.src = look.src;
    product.width = look.width;
    product.height = look.height;
    product.alt = look.alt;
    cover.dataset.look = String(next);
    name.textContent = look.name;
    count.textContent = String(next + 1).padStart(2, '0') + ' / ' + String(looks.length).padStart(2,'0');
    if (!reduce.matches && product.animate) {
      moving = product.animate([
        {opacity: 0, transform: 'translateX(' + (step * 12) + '%) rotate(' + (step * 7) + 'deg) scale(.90)'},
        {opacity: 1, transform: 'none'}
      ], {duration: 660, easing: 'cubic-bezier(.18,.85,.24,1)'});
      caption.animate([{opacity:.3,transform:'translateY(4px)'},{opacity:1,transform:'none'}], {duration:360,easing:'ease-out'});
      sweep(480);
    }
    schedule();
  }

  stage.querySelectorAll('[data-step]').forEach(button => {
    button.addEventListener('click', () => changeFrame(Number(button.dataset.step)));
  });
  stage.addEventListener('keydown', event => {
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      changeFrame(event.key === 'ArrowRight' ? 1 : -1);
    }
  });
  stage.addEventListener('pointerdown', event => {
    if (event.pointerType === 'touch' && !event.target.closest('button')) {
      touch = {x: event.clientX, y: event.clientY, id: event.pointerId};
      schedule();
    }
  });
  stage.addEventListener('pointerup', event => {
    if (touch?.id !== event.pointerId) return;
    const dx = event.clientX - touch.x;
    const dy = event.clientY - touch.y;
    touch = null;
    if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.5) changeFrame(dx < 0 ? 1 : -1);
    else schedule();
  });
  stage.addEventListener('pointercancel', () => { touch = null; schedule(); });

  function centre() {
    stage.style.setProperty('--px','0');
    stage.style.setProperty('--py','0');
  }
  stage.addEventListener('pointermove', event => {
    if (reduce.matches || !fine.matches || event.pointerType === 'touch') return;
    const rect = stage.getBoundingClientRect();
    stage.style.setProperty('--px', ((event.clientX - rect.left) * 2 / rect.width - 1).toFixed(3));
    stage.style.setProperty('--py', ((event.clientY - rect.top) * 2 / rect.height - 1).toFixed(3));
  }, {passive:true});
  stage.addEventListener('pointerleave', centre);

  let scheduled = false;
  function scrollFrame() {
    scheduled = false;
    if (reduce.matches) return;
    const rect = cover.getBoundingClientRect();
    if (rect.bottom >= 0) stage.style.setProperty('--depth', Math.max(0,-rect.top / rect.height).toFixed(3));
  }
  window.addEventListener('scroll', () => {
    if (!reduce.matches && !scheduled && scrollY < cover.offsetHeight + innerHeight) {
      scheduled = true;
      requestAnimationFrame(scrollFrame);
    }
  }, {passive:true});
  reduce.addEventListener('change', () => {
    if (reduce.matches) {
      setPlaying(false);
      centre(); moving?.cancel(); reflectionMotion?.cancel(); stage.style.removeProperty('--depth');
    }
  });
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          if (!reduce.matches) entry.target.classList.add('arrives');
          observer.unobserve(entry.target);
        }
      }
    }, {threshold:.12});
    document.querySelectorAll('.home-feature,.shelf-list .frame-row,.vision-heading,.desk-photo,.visit-info').forEach(el => observer.observe(el));
  }
  function followGuideBookmark() {
    const key = location.hash.slice(1);
    if (key === 'archive') location.replace('gallery.html#archive');
    if (['fitting-chart','lens-lab','two-names','examination','marginalia','kids-advice','contact-advice'].includes(key)) {
      location.replace('guide.html#' + key);
    }
  }
  followGuideBookmark();
  addEventListener('hashchange',followGuideBookmark);
})();
