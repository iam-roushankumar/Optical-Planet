/* Enhance the readable guide and the direct shop enquiry when JavaScript is available. */
(function dailyRoutines() {
  const chooser = document.querySelector('.routine-links');
  if (!chooser) return;
  const links = [...chooser.querySelectorAll('a')];
  const panels = links.map(link => document.getElementById(link.hash.slice(1)));
  const remember = document.getElementById('remember-routine');
  const storageKey = 'optical-planet.care.routine';
  let saved;
  try {
    saved = localStorage.getItem(storageKey);
    document.getElementById('remember-control').hidden = false;
  } catch { /* All four routines also work in a private session. */ }

  function select(index) {
    links.forEach((link, i) => {
      const active = i === index;
      link.setAttribute('aria-selected', String(active));
      link.tabIndex = active ? 0 : -1;
      panels[i].hidden = !active;
    });
  }

  function saveChoice() {
    try {
      if (remember.checked) localStorage.setItem(storageKey, links.find(link => link.tabIndex === 0).hash);
      else localStorage.removeItem(storageKey);
    } catch {
      remember.checked = false;
      document.getElementById('remember-control').hidden = true;
    }
  }

  function activate(index) {
    select(index);
    history.replaceState(history.state, '', links[index].hash);
    saveChoice();
  }

  chooser.setAttribute('role', 'tablist');
  links.forEach((link, i) => {
    link.setAttribute('role', 'tab');
    link.setAttribute('aria-controls', panels[i].id);
    panels[i].setAttribute('role', 'tabpanel');
    panels[i].setAttribute('aria-labelledby', link.id);
    panels[i].tabIndex = 0;
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      activate(i);
    });
    link.addEventListener('keydown', event => {
      const next = {
        Home: 0, End: links.length - 1,
        ArrowRight: (i + 1) % links.length, ArrowLeft: (i + links.length - 1) % links.length
      }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      activate(next);
      links[next].focus();
    });
  });

  const savedIndex = links.findIndex(link => link.hash === saved);
  const linkedIndex = links.findIndex(link => link.hash === location.hash);
  remember.checked = savedIndex >= 0;
  select(linkedIndex >= 0 ? linkedIndex : Math.max(0, savedIndex));
  remember.addEventListener('change', saveChoice);
  function followFragment() {
    const index = links.findIndex(link => link.hash === location.hash);
    if (index >= 0) select(index);
    const answer = document.getElementById(location.hash.slice(1));
    if (answer?.matches('.habit-answers details')) answer.open = true;
  }
  followFragment();
  addEventListener('hashchange', followFragment);
})();

(function screenBreaks() {
  const device = document.querySelector('.break-device');
  if (!device) return;
  const status = device.querySelector('.timer-status');
  const value = device.querySelector('.timer-value');
  const startBreak = device.querySelector('[data-timer="break"]');
  const startWork = device.querySelector('[data-timer="work"]');
  const cancel = device.querySelector('[data-timer="cancel"]');
  const sound = document.getElementById('break-sound');
  const Audio = window.AudioContext || window.webkitAudioContext;
  const originalTitle = document.title;
  let audio;
  let interval;
  let deadline;

  async function enableChime() {
    if (!Audio || !sound.checked) return;
    try {
      audio ??= new Audio();
      if (audio.state === 'suspended') await audio.resume();
    } catch { sound.checked = false; }
  }
  function chime() {
    if (!sound.checked || audio?.state !== 'running') return;
    const note = audio.createOscillator();
    const volume = audio.createGain();
    const now = audio.currentTime;
    note.frequency.value = 660;
    volume.gain.setValueAtTime(.001, now);
    volume.gain.exponentialRampToValueAtTime(.08, now + .025);
    volume.gain.exponentialRampToValueAtTime(.001, now + .6);
    note.connect(volume);
    volume.connect(audio.destination);
    note.onended = () => { note.disconnect(); volume.disconnect(); };
    note.start(now);
    note.stop(now + .62);
  }
  const prompts = {
    ready: 'Ready for a distance break',
    work: 'Screen break reminder running',
    due: 'Time for a break. Start when you’re ready.',
    break: 'Look away now. Let your eyes rest.',
    done: 'Break complete. Return when you’re ready.'
  };
  function phase(next) {
    const active = next === 'break' || next === 'work';
    const focused = document.activeElement;
    device.dataset.phase = next;
    status.textContent = prompts[next];
    startBreak.hidden = active;
    startWork.hidden = active;
    cancel.hidden = !active;
    if (focused === cancel && !active) startBreak.focus({preventScroll:true});
    if ((focused === startWork || focused === startBreak) && active) cancel.focus({preventScroll:true});
  }
  function tick() {
    const current = device.dataset.phase;
    if (current !== 'work' && current !== 'break') return;
    const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    device.style.setProperty('--time-left', (seconds / (current === 'work' ? 1200 : 20)) * 100 + '%');
    const mins = String(Math.floor(seconds / 60)).padStart(2, '0');
    const secs = String(seconds % 60).padStart(2, '0');
    value.textContent = mins + ':' + secs;
    document.title = value.textContent + ' · ' + (current === 'work' ? 'Break reminder' : 'Distance break');
    if (seconds > 0) return;
    clearInterval(interval);
    phase(current === 'work' ? 'due' : 'done');
    document.title = (current === 'work' ? 'Time for a screen break' : 'Break complete') + ' · Optical Planet';
    chime();
  }
  function start(next, seconds) {
    clearInterval(interval);
    enableChime();
    deadline = Date.now() + seconds * 1000;
    phase(next);
    tick();
    interval = setInterval(tick, 500);
  }
  cancel.addEventListener('click', () => {
    clearInterval(interval);
    phase('ready');
    device.style.removeProperty('--time-left');
    value.textContent = '00:20';
    document.title = originalTitle;
  });
  sound.addEventListener('change', enableChime);
  startBreak.addEventListener('click', () => start('break', 20));
  startWork.addEventListener('click', () => start('work', 20 * 60));
  document.addEventListener('visibilitychange', tick);
  addEventListener('pageshow', tick);
  document.getElementById('sound-control').hidden = !Audio;
  device.hidden = false;
})();

(function planEyeTest() {
  const form = document.getElementById('test-enquiry');
  if (!form) return;
  const day = document.getElementById('visit-day');
  const time = document.getElementById('visit-time');
  const zone = 'Asia/Kolkata';
  const format = new Intl.DateTimeFormat('en-IN', {
    weekday: 'short', month: 'short', day: 'numeric', year: 'numeric', timeZone: zone
  });
  const clock = new Intl.DateTimeFormat('en-GB', {hour:'2-digit', hourCycle:'h23', timeZone:zone});
  function refreshDays() {
    const now = Date.now();
    const today = format.format(now);
    const hour = Number(clock.format(now));
    const first = hour >= 21 ? 1 : 0;
    const listKey = today + '/' + first;
    if (day.dataset.listKey !== listKey) {
      const preferred = day.value;
      day.length = 1;
      for (let i = first; i < first + 7; i++) {
        const date = format.format(now + i * 86400000);
        day.add(new Option(i === 0 ? 'Today · ' + date : date, date));
      }
      day.dataset.listKey = listKey;
      day.value = preferred;
      if (day.selectedIndex < 0) day.selectedIndex = 0;
    }
    for (const option of time.querySelectorAll('[data-until]')) {
      option.disabled = day.value === today && hour >= Number(option.dataset.until);
      if (option.disabled && option.selected) time.selectedIndex = 0;
    }
  }
  function compose() {
    refreshDays();
    const when = day.value ? 'My preferred day is ' + day.value + '.' : 'I’d like the next available day.';
    const preferredTime = time.value ? ' I prefer the ' + time.value.toLowerCase() + '.' : '';
    form.elements.text.value = 'Hello Optical Planet, I’d like to visit your Basni shop for a spectacle power check. ' +
      when + preferredTime + ' Could you confirm an available time and the fee?';
  }
  compose();
  form.addEventListener('change', compose);
  form.addEventListener('submit', compose);
  addEventListener('pageshow', refreshDays);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refreshDays(); });
  form.hidden = false;
  document.getElementById('test-fallback').hidden = true;
})();
