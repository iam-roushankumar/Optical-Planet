(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const canvas = $('try-canvas');
  const ctx = canvas.getContext('2d');
  const preview = $('sample-frame');
  const select = $('try-frame');
  const size = $('try-size');
  const pd = $('try-pd');
  const pdFit = $('pd-fit');
  const defaultPdMm = 63;
  const unmeasuredWidthRatio = 2.12;
  // Measured pupil-to-pupil distance as a percentage of the sample photo width.
  const sampleEyeSpanPercent = 18.2;
  const camera = $('use-camera');
  const file = $('face-photo');
  const clear = $('clear-source');
  const mark = $('place-eyes');
  const status = $('try-status');
  const sample = document.querySelector('.try-sample');
  const freeze = $('freeze-view');
  let source, stream, video, eyes, marking, frame, detector;
  let frameToEyeSpan;
  let cameraPending = false;
  let session = 0, frameRequest = 0, animation, detectionTimer;

  function say(text) {
    if (status.textContent !== text) status.textContent = text;
  }
  function updateSizing() {
    const frontMm = Number(select.selectedOptions[0].dataset.estimatedFrontMm);
    const valid = pd.validity.valid;
    const personalPd = valid && pd.value ? pd.valueAsNumber : defaultPdMm;
    frameToEyeSpan = frontMm > 0 ? frontMm / personalPd : unmeasuredWidthRatio;
    const sampleRatio = frontMm > 0 ? frontMm / defaultPdMm : unmeasuredWidthRatio;
    preview.style.width = (sampleEyeSpanPercent * sampleRatio) + '%';
    pdFit.hidden = !(frontMm > 0);
    pd.setAttribute('aria-invalid', String(!valid));
    $('pd-error').hidden = valid;
  }
  function chooseFrame() {
    const option = select.selectedOptions[0];
    const key = option.value;
    updateSizing();
    $('try-model-link').href = 'frames/' + key + '.html';
    $('try-model-name').textContent = option.text;
    $('try-colour').textContent = option.dataset.shape + ' · ' + option.dataset.colour;
    const measurements = $('try-measurements');
    measurements.hidden = !option.dataset.size;
    if (option.dataset.size) {
      const [lens, bridge, temple] = option.dataset.size.split(' ');
      measurements.textContent = 'Lens ' + lens + ' mm · Bridge ' + bridge + ' mm · Temple ' + temple + ' mm';
    }
    const save = document.querySelector('[data-save]');
    save.dataset.save = key;
    save.dataset.title = option.text;
    $('sun-front-note').hidden = option.dataset.kind !== 'Sun';
    const url = new URL(location.href);
    url.searchParams.set('frame', key);
    history.replaceState(null, '', url);
    const ticket = ++frameRequest;
    frame = null;
    preview.alt = option.text + ' front view';
    preview.src = 'images/try-on/' + key + '.webp';
    preview.decode().then(() => {
      if (ticket !== frameRequest) return;
      frame = preview;
      paint();
    }).catch(() => {
      if (ticket === frameRequest) say('This frame image could not load. Choose another frame or reload the page.');
    });
  }
  const requested = new URLSearchParams(location.search).get('frame');
  if ([...select.options].some(option => option.value === requested)) select.value = requested;
  select.addEventListener('change', chooseFrame);
  for (const step of document.querySelectorAll('.try-step button')) {
    step.addEventListener('click', () => {
      select.selectedIndex = (select.selectedIndex + Number(step.dataset.step) + select.length) % select.length;
      select.dispatchEvent(new Event('change', { bubbles:true }));
    });
  }
  chooseFrame();
  if (!ctx) { say('This browser cannot display a fitting preview. You can still view the frame details.'); return; }
  document.querySelector('.try-actions').hidden = false;
  document.querySelector('.try-controls').hidden = false;
  document.querySelector('.try-step').hidden = false;

  function stop({keepFit = false} = {}) {
    ++session;
    cancelAnimationFrame(animation);
    clearTimeout(detectionTimer);
    if (stream) stream.getTracks().forEach(track => track.stop());
    if (video) { video.pause(); video.srcObject = null; }
    stream = video = source = eyes = marking = null;
    canvas.width = canvas.height = 1;
    canvas.hidden = clear.hidden = mark.hidden = freeze.hidden = $('adjust-fit').hidden = true;
    canvas.classList.remove('is-marking');
    canvas.removeAttribute('tabindex');
    sample.hidden = false;
    $('try-mode').textContent = 'Sample portrait';
    cameraPending = false;
    camera.textContent = 'Use camera';
    if (!keepFit) {
      size.value = '100';
      $('try-scale').textContent = '100%';
      pd.value = '';
      pdFit.open = false;
      updateSizing();
    }
    file.value = '';
    say('');
  }
  clear.addEventListener('click', stop);
  window.addEventListener('pagehide', stop);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && (video || cameraPending)) stop();
  });

  function drawSource(context, width, height) {
    context.save();
    if (source === video) { context.translate(width, 0); context.scale(-1, 1); }
    context.drawImage(source, 0, 0, width, height);
    context.restore();
  }
  function target(point) {
    const radius = Math.max(5, canvas.width * .012);
    ctx.beginPath();
    ctx.arc(point.x, point.y, radius, 0, 2 * Math.PI);
    ctx.lineWidth = 3;
    ctx.strokeStyle = '#20342a';
    ctx.stroke();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = 'white';
    ctx.stroke();
  }
  function paint() {
    if (!source || (source === video && video.readyState < 2)) return;
    const {width, height} = canvas;
    drawSource(ctx, width, height);
    if (eyes && frame) {
      const [a, b] = eyes;
      const dx = b.x - a.x, dy = b.y - a.y;
      const frameWidth = Math.hypot(dx,dy) * frameToEyeSpan * Number(size.value) / 100;
      const height = frameWidth * frame.naturalHeight / frame.naturalWidth;
      ctx.save();
      ctx.translate((a.x+b.x)/2, (a.y+b.y)/2);
      ctx.rotate(Math.atan2(dy,dx));
      ctx.drawImage(frame, -frameWidth/2, -height*.44, frameWidth, height);
      ctx.restore();
    }
    if (marking) {
      if (marking.first) target(marking.first);
      target(marking.cursor);
    }
  }
  function startSource(media, width, height) {
    source = media;
    canvas.parentElement.style.setProperty('--preview-ratio', String(width / height));
    const ratio = Math.min(1, 1000 / Math.max(width,height));
    canvas.width = Math.max(1, Math.round(width*ratio));
    canvas.height = Math.max(1, Math.round(height*ratio));
    canvas.hidden = mark.hidden = false;
    clear.hidden = Boolean(video);
    freeze.hidden = !video;
    $('try-mode').textContent = video ? 'Live camera' : 'Your photo';
    sample.hidden = true;
    paint();
  }
  function renderVideo() {
    if (!video || source !== video) return;
    if (video.videoWidth && video.videoHeight && Math.abs(canvas.width/canvas.height - video.videoWidth/video.videoHeight) > .02) {
      eyes = null;
      startSource(video, video.videoWidth, video.videoHeight);
    }
    paint();
    animation = requestAnimationFrame(renderVideo);
  }

  // Load only the detector and eye landmarks, on first use of a face source.
  async function loadModels() {
    if (!window.faceapi) {
      await new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = 'vendor/face-api/face-api.min.js';
        script.onload = resolve;
        script.onerror = () => { script.remove(); reject(new Error('Detector unavailable')); };
        document.head.append(script);
      });
    }
    const api = window.faceapi;
    const folder = 'vendor/face-api/weights';
    await Promise.all([api.nets.tinyFaceDetector.loadFromUri(folder), api.nets.faceLandmark68TinyNet.loadFromUri(folder)]);
    return api;
  }
  async function align(ticket) {
    const current = () => ticket === session && source && !marking;
    say('Loading eye alignment…');
    try {
      detector ??= loadModels().catch(error => { detector = null; throw error; });
      const api = await detector;
      if (!current()) return;
      const input = document.createElement('canvas');
      const context = input.getContext('2d', {willReadFrequently:true});
      const find = (input, inputSize) => api.detectSingleFace(input,
        new api.TinyFaceDetectorOptions({inputSize, scoreThreshold:.4})).withFaceLandmarks(true);
      say('Looking for your eyes…');
      async function detect() {
        if (!current()) return;
        const ratio = Math.min(1, 480 / Math.max(canvas.width,canvas.height));
        const width = Math.max(1, Math.round(canvas.width*ratio));
        const height = Math.max(1, Math.round(canvas.height*ratio));
        if (input.width !== width || input.height !== height) { input.width = width; input.height = height; }
        drawSource(context, input.width, input.height);
        let result = await find(input, 320);
        if (!result && current() && !video) result = await find(input, 224);
        if (!current()) return;
        if (result) {
          const center = points => ({
            x: points.reduce((sum,p) => sum+p.x,0)/points.length*canvas.width/input.width,
            y: points.reduce((sum,p) => sum+p.y,0)/points.length*canvas.height/input.height
          });
          const found = [center(result.landmarks.getLeftEye()), center(result.landmarks.getRightEye())].sort((a,b) => a.x-b.x);
          // Steady small movements without dragging the frame behind a larger turn.
          if (video && eyes && found.every((p,i) => Math.hypot(p.x-eyes[i].x, p.y-eyes[i].y) < canvas.width*.035)) {
            eyes = found.map((p,i) => ({x:p.x*.65+eyes[i].x*.35, y:p.y*.65+eyes[i].y*.35}));
          } else eyes = found;
          say(video ? 'Following your eyes. Face the camera for the clearest preview.' : 'Frame aligned. Choose another model to compare.');
        } else {
          eyes = null;
          say(video ? 'Look straight at the camera, or mark your eye positions.' : 'Eyes could not be located. Mark the two eye positions on your photo.');
        }
        $('adjust-fit').hidden = !eyes;
        paint();
        if (video) detectionTimer = setTimeout(() => detect().catch(failed), 140);
      }
      await detect();
    } catch { failed(); }
    function failed() {
      if (!current()) return;
      eyes = null;
      $('adjust-fit').hidden = true;
      paint();
      say('Automatic alignment is unavailable. Use “Mark eye positions” to place the frame.');
    }
  }

  camera.addEventListener('click', async () => {
    if (video || cameraPending) { stop(); return; }
    stop();
    if (!navigator.mediaDevices?.getUserMedia) {
      say('Camera access is unavailable in this browser. Choose a front-facing photo.');
      return;
    }
    const ticket = session;
    cameraPending = true;
    camera.textContent = 'Cancel camera';
    say('Allow camera access to start the live preview.');
    try {
      const opened = await navigator.mediaDevices.getUserMedia({audio:false, video:{facingMode:'user', width:{ideal:720}, height:{ideal:720}}});
      if (ticket !== session) { opened.getTracks().forEach(track => track.stop()); return; }
      stream = opened;
      stream.getVideoTracks()[0].addEventListener('ended', () => {
        if (session === ticket) { stop(); say('Camera disconnected. Reopen it or choose a photo.'); }
      }, {once:true});
      video = document.createElement('video');
      video.muted = video.playsInline = true;
      video.srcObject = stream;
      await video.play();
      if (ticket !== session) return;
      cameraPending = false;
      camera.textContent = 'Stop camera';
      startSource(video, video.videoWidth, video.videoHeight);
      renderVideo();
      align(ticket);
    } catch (error) {
      if (ticket !== session) return;
      stop();
      say(error.name === 'NotAllowedError' ? 'Camera permission was declined. Choose a photo or allow camera access in your browser.' :
        'The camera could not start. Choose a photo or try the camera again.');
    }
  });

  $('use-photo').addEventListener('click', () => file.click());
  file.addEventListener('change', async () => {
    const photo = file.files[0];
    if (!photo) return;
    stop();
    const ticket = session;
    const local = URL.createObjectURL(photo);
    say('Opening your photo…');
    try {
      const img = new Image();
      img.src = local;
      await img.decode();
      if (ticket !== session) return;
      const still = document.createElement('canvas');
      const factor = Math.min(1, 1000/Math.max(img.naturalWidth,img.naturalHeight));
      still.width = Math.max(1, Math.round(img.naturalWidth*factor));
      still.height = Math.max(1, Math.round(img.naturalHeight*factor));
      still.getContext('2d').drawImage(img,0,0,still.width,still.height);
      startSource(still, still.width, still.height);
      align(ticket);
    } catch {
      if (ticket === session) say('This image could not be opened. Choose a JPEG, PNG or WebP photo.');
    } finally { URL.revokeObjectURL(local); }
  });
  size.addEventListener('input', () => { $('try-scale').textContent = size.value+'%'; paint(); });
  pd.addEventListener('input', () => { updateSizing(); paint(); });

  function freezeCamera() {
    const aligned = eyes;
    const still = document.createElement('canvas');
    still.width = canvas.width;
    still.height = canvas.height;
    drawSource(still.getContext('2d'), still.width, still.height);
    stop({keepFit: true});
    startSource(still, still.width, still.height);
    eyes = aligned;
    $('adjust-fit').hidden = !eyes;
    paint();
  }
  freeze.addEventListener('click', () => {
    if (!video) return;
    freezeCamera();
    if (eyes) say('View frozen. The camera is off. Switch frames to compare.');
    else align(session);
    select.focus({preventScroll:true});
  });
  mark.addEventListener('click', () => {
    if (!source) return;
    if (video) freezeCamera();
    ++session;
    eyes = null;
    $('adjust-fit').hidden = true;
    marking = {cursor:{x:canvas.width*.35,y:canvas.height*.45}};
    canvas.classList.add('is-marking');
    canvas.tabIndex = 0;
    canvas.focus();
    say('Tap one pupil, or move the marker with the arrow keys and press Enter.');
    paint();
  });
  function place(point) {
    if (!marking) return;
    if (!marking.first) {
      marking.first = point;
      marking.cursor = {x:canvas.width*.65,y:point.y};
      say('Mark the other pupil to position the frame.');
    } else if (Math.hypot(marking.first.x-point.x, marking.first.y-point.y) < canvas.width*.025) {
      say('Choose a separate point at the other pupil.');
    } else {
      eyes = [marking.first, point].sort((a,b) => a.x-b.x);
      marking = null;
      canvas.classList.remove('is-marking');
      canvas.removeAttribute('tabindex');
      $('adjust-fit').hidden = false;
      say('Frame positioned. Adjust the scale or choose another model.');
    }
    paint();
  }
  canvas.addEventListener('click', event => {
    if (!marking) return;
    const rect = canvas.getBoundingClientRect();
    const factor = Math.min(rect.width/canvas.width, rect.height/canvas.height);
    const x = (event.clientX-rect.left-(rect.width-canvas.width*factor)/2)/factor;
    const y = (event.clientY-rect.top-(rect.height-canvas.height*factor)/2)/factor;
    if (x>=0 && x<=canvas.width && y>=0 && y<=canvas.height) place({x,y});
  });
  canvas.addEventListener('keydown', event => {
    if (!marking) return;
    const p = marking.cursor;
    const step = event.shiftKey ? 1 : Math.max(2,canvas.width/100);
    if (event.key === 'Enter' || event.key === ' ') place({...p});
    else if (event.key === 'ArrowLeft') p.x = Math.max(0,p.x-step);
    else if (event.key === 'ArrowRight') p.x = Math.min(canvas.width,p.x+step);
    else if (event.key === 'ArrowUp') p.y = Math.max(0,p.y-step);
    else if (event.key === 'ArrowDown') p.y = Math.min(canvas.height,p.y+step);
    else return;
    event.preventDefault();
    paint();
  });
})();
