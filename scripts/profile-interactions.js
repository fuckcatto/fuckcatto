'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const list = $('replay-list');
  if (list) {
    const entries = [...list.querySelectorAll('.replay-slide')];
    const diffs = [...document.querySelectorAll('#code-list .code-slide')];
    const prev = $('replay-prev'), next = $('replay-next'), label = $('replay-index');
    let index = 0, timer;
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    function show(i) {
      if (!entries.length) return;
      index = (i + entries.length) % entries.length;
      entries.forEach((entry, j) => { entry.hidden = j !== index; });
      diffs.forEach((entry, j) => { entry.hidden = j !== index; });
      if (label) label.textContent = (index + 1) + ' / ' + entries.length;
    }
    function schedule() {
      clearInterval(timer);
      if (!reduced.matches && !document.hidden && entries.length > 1 && !list.matches(':hover') && !list.contains(document.activeElement) && !$('code-list').contains(document.activeElement) && !$('code-list').matches(':hover')) timer = setInterval(() => show(index + 1), 6500);
    }
    prev.disabled = next.disabled = entries.length < 2;
    prev.addEventListener('click', () => { show(index - 1); schedule(); });
    next.addEventListener('click', () => { show(index + 1); schedule(); });
    for (const node of [list, $('code-list')]) {
      node.addEventListener('mouseenter', schedule);
      node.addEventListener('mouseleave', schedule);
      node.addEventListener('focusin', schedule);
      node.addEventListener('focusout', () => setTimeout(schedule, 0));
    }
    document.addEventListener('visibilitychange', schedule);
    reduced.addEventListener('change', schedule);
    show(0); schedule();
  }
  const audio = $('profile-audio');
  if (!audio) return;
  const title = $('track-title'), artist = $('track-artist'), picker = $('track-files');
  const prev = $('track-prev'), play = $('track-play'), next = $('track-next');
  const playPath = 'm8 5 12 7-12 7z', pausePath = 'M7 5h4v14H7zM13 5h4v14h-4z';
  let queue = [], index = -1, localUrls = [];
  function sync() {
    const active = index >= 0 && index < queue.length;
    play.disabled = !active;
    prev.disabled = next.disabled = queue.length < 2;
    play.querySelector('path').setAttribute('d', audio.paused ? playPath : pausePath);
    play.setAttribute('aria-label', audio.paused ? 'Play' : 'Pause');
  }
  function start() { audio.play().catch(() => { artist.textContent = 'Unable to play this file'; sync(); }); }
  function select(i, autoplay = false) {
    if (!queue.length) return;
    index = (i + queue.length) % queue.length;
    const t = queue[index];
    audio.pause(); audio.src = t.src;
    title.textContent = t.title; artist.textContent = t.artist || 'Unknown artist';
    if (autoplay) start();
    sync();
  }
  picker.addEventListener('change', () => {
    const files = [...picker.files].filter(f => f.type.startsWith('audio/') || /\.(mp3|wav|ogg|m4a|flac|aac)$/i.test(f.name));
    if (!files.length) return;
    audio.pause(); audio.removeAttribute('src'); audio.load();
    localUrls.forEach(URL.revokeObjectURL); localUrls = [];
    queue = files.map(file => {
      const src = URL.createObjectURL(file); localUrls.push(src);
      const name = file.name.replace(/\.[^.]+$/, ''), parts = name.split(' - ');
      return {src, artist: parts.length > 1 ? parts.shift() : '', title: parts.join(' - ') || name};
    });
    select(0); picker.value = '';
  });
  play.addEventListener('click', () => audio.paused ? start() : audio.pause());
  prev.addEventListener('click', () => select(index - 1, !audio.paused));
  next.addEventListener('click', () => select(index + 1, !audio.paused));
  audio.addEventListener('ended', () => { if (queue.length > 1) select(index + 1, true); else { audio.currentTime = 0; sync(); } });
  audio.addEventListener('play', sync); audio.addEventListener('pause', sync);
  audio.addEventListener('error', () => { if (index >= 0) artist.textContent = 'Unable to load this track'; sync(); });
  fetch('data/music.json').then(r => r.ok ? r.json() : []).then(tracks => {
    if (queue.length || !Array.isArray(tracks)) return;
    queue = tracks.filter(t => t && typeof t.src === 'string' && /^assets\/audio\/[a-z0-9_./% -]+\.(mp3|wav|ogg|m4a|flac|aac)$/i.test(t.src) && !t.src.includes('..') && typeof t.title === 'string').map(t => ({src:t.src,title:t.title,artist:typeof t.artist==='string'?t.artist:''}));
    if (queue.length) select(0);
  }).catch(() => {});
  sync();
})();
