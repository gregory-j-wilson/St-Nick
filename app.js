// One <audio> element plays one long recording. Android keeps that going with the
// screen off, which it does not do for browser speech or for a playlist of clips.
{
  const show = window.PROGRAMME, items = show.items;
  const stories = items.filter(i => i.kind === 'story');
  const $ = id => document.getElementById(id);
  const audio = new Audio();
  audio.loop = true;
  audio.preload = 'auto';
  const media = navigator.mediaSession;
  const KEY = 'stnick-' + show.edition;
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch {}
  const heard = new Set(saved.heard || []);
  let current = null, ready = false, lastSave = 0, lastTime = 0;

  const save = () => { try { localStorage.setItem(KEY, JSON.stringify({ at: audio.currentTime, heard: [...heard] })); } catch {} };
  const clock = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
  const indexAt = t => items.findLastIndex(i => t >= i.at - 0.05);

  // Scenery
  let art = '';
  for (const [x, y, s] of [[418, 150, 1], [476, 140, 1], [534, 130, 1]])
    art += `<g transform="translate(${x} ${y}) scale(${s})" fill="#4a2417" stroke="#4a2417" stroke-linecap="round"><ellipse cx="0" cy="0" rx="20" ry="9" stroke="none"/><path d="M14 -4L24 -20L32 -18L22 2Z" stroke="none"/><ellipse cx="31" cy="-19" rx="8" ry="4.5" stroke="none"/><path d="M-14 4L-26 18M-10 5L-16 20M12 5L24 16M8 6L16 20M25 -22L20 -36M22 -30L14 -33M27 -22L30 -36M29 -30L36 -34" fill="none" stroke-width="3"/></g>`;
  $('deer').innerHTML = art;
  art = '';
  for (const [x, w, h, c] of [[-20, 130, 96, '#17394a'], [96, 104, 66, '#1f4858'], [196, 120, 92, '#17394a'], [312, 96, 58, '#1f4858'], [404, 126, 88, '#17394a'], [528, 100, 64, '#1f4858'], [624, 116, 98, '#17394a'], [736, 110, 70, '#1f4858']]) {
    const top = 420 - h, mid = x + w / 2;
    art += `<path d="M${x + w * .7} ${top - 46}h16v40h-16z" fill="${c}"/><path d="M${x + w * .7 - 3} ${top - 50}h22v8h-22z" fill="#f4f6f4"/><path d="M${x} 420V${top}L${mid} ${top - 44}L${x + w} ${top}V420Z" fill="${c}"/><path d="M${x - 8} ${top + 6}L${mid} ${top - 50}L${x + w + 8} ${top + 6}L${x + w - 6} ${top + 6}L${mid} ${top - 32}L${x + 8} ${top + 6}Z" fill="#f4f6f4"/>`;
    for (const wx of [x + w * .22, x + w * .6]) art += `<path d="M${wx} ${top + 14}h18v22h-18z" fill="#ffd98a"/><path d="M${wx + 9} ${top + 14}v22M${wx} ${top + 25}h18" stroke="${c}" stroke-width="2"/>`;
  }
  $('town').innerHTML = art;
  art = '';
  for (let i = 0; i < 60; i++) art += `<circle cx="${(i * 173) % 800}" cy="${(i * 89) % 400}" r="${1.4 + i % 3}" opacity="${0.4 + (i % 4) / 7}"/>`;
  $('snow').innerHTML = art;

  // Dial marks and delivery list
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  const rows = items.map((item, i) => {
    const mark = el('i', item.kind);
    mark.style.left = item.at / show.length * 100 + '%';
    $('marks').append(mark);
    const li = el('li', item.kind), stop = el('div', 'stop'), words = el('span'), play = el('button', '', 'Play');
    play.setAttribute('aria-label', 'Play ' + item.title);
    play.onclick = () => go(i);
    words.append(el('b', '', item.title), item.place);
    stop.append(el('span', 'box'), words, play);
    li.append(stop);
    if (item.text) {
      const more = el('details'), last = el('p'), link = el('a', '', `Full report at ${item.source}, ${item.date}`);
      more.append(el('summary', '', 'Read it'), ...item.text.map(t => el('p', '', t)));
      link.href = item.url;
      last.append(link);
      more.append(last);
      li.append(more);
    }
    $('stops').append(li);
    return li;
  });
  function tick() {
    rows.forEach((r, i) => r.classList.toggle('done', heard.has(items[i].title)));
    const n = stories.filter(s => heard.has(s.title)).length;
    $('count').textContent = n === stories.length ? `All ${n} stories delivered. Merry Christmas!` : `${n} of ${stories.length} stories delivered`;
  }

  function update() {
    const t = audio.currentTime, i = indexAt(t);
    $('time').textContent = clock(t);
    $('left').textContent = clock(Math.max(0, show.length - t)) + ' left';
    $('seek').value = t / show.length * 1000;
    $('needle').style.left = Math.min(100, t / show.length * 100) + '%';
    if (i !== current) {
      // Tick a story off only when it played through into the next item
      const before = items[current];
      if (before && !audio.paused && t - lastTime < 3 && (i === current + 1 || (i === -1 && lastTime > show.length - 5))) { heard.add(before.title); tick(); save(); }
      current = i;
      const item = items[i];
      $('now').textContent = item ? item.title : 'Good news for the road';
      $('where').textContent = item ? item.place : 'Christmas Eve programme';
      rows.forEach((r, k) => r.classList.toggle('on', k === i));
      if (media && window.MediaMetadata) media.metadata = new MediaMetadata({
        title: item ? item.title : 'Good news for the road', artist: item ? item.place : 'Christmas Eve programme', album: 'St. Nick Radio',
        artwork: [{ src: new URL('icon-512.png', location.href).href, sizes: '512x512', type: 'image/png' }]
      });
    }
    lastTime = t;
    if (media?.setPositionState && audio.duration) try { media.setPositionState({ duration: audio.duration, position: Math.min(t, audio.duration), playbackRate: 1 }); } catch {}
  }

  const play = () => audio.play().catch(() => { $('msg').textContent = 'The phone blocked the sound. Tap Play again.'; });
  const seek = t => { audio.currentTime = t; lastTime = t - 9; update(); };
  function go(i) { if (ready) { seek(i < 0 || i >= items.length ? 0 : items[i].at); play(); } }
  const next = () => go(indexAt(audio.currentTime) + 1);
  const prev = () => { const i = indexAt(audio.currentTime); go(i >= 0 && audio.currentTime - items[i].at > 5 ? i : i - 1); };

  $('play').onclick = () => audio.paused ? play() : audio.pause();
  $('next').onclick = next;
  $('prev').onclick = prev;
  $('seek').oninput = e => { if (ready) seek(e.target.value / 1000 * show.length); };
  audio.onplay = () => { $('play').textContent = 'Pause'; document.body.classList.add('playing'); if (media) media.playbackState = 'playing'; };
  audio.onpause = () => { $('play').textContent = 'Play'; document.body.classList.remove('playing'); if (media) media.playbackState = 'paused'; save(); };
  audio.ontimeupdate = () => { update(); if (Date.now() - lastSave > 10000) { lastSave = Date.now(); save(); } };
  audio.onloadedmetadata = () => {
    if (ready) return;
    ready = true;
    if (saved.at > 5 && saved.at < show.length - 20) audio.currentTime = saved.at;
    $('play').disabled = false;
    $('play').textContent = 'Play';
    $('msg').textContent = 'Ready. Press Play before you set off, then lock the phone. It keeps going through dead spots.';
    update();
  };
  if (media) for (const [name, fn] of Object.entries({
    play, pause: () => audio.pause(), nexttrack: next, previoustrack: prev, seekto: e => seek(e.seekTime),
    seekforward: () => seek(Math.min(audio.currentTime + 15, show.length - 1)), seekbackward: () => seek(Math.max(audio.currentTime - 15, 0))
  })) try { media.setActionHandler(name, fn); } catch {}

  // Pull the whole recording down first, so losing signal on a route does not matter
  async function load() {
    try {
      const res = await fetch('programme.mp3');
      if (!res.ok) throw new Error(res.status);
      const reader = res.body.getReader(), parts = [];
      let got = 0;
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        parts.push(value);
        got += value.length;
        $('msg').textContent = `Loading the programme: ${Math.min(100, Math.round(got / show.bytes * 100))}%`;
      }
      audio.src = URL.createObjectURL(new Blob(parts, { type: 'audio/mpeg' }));
    } catch {
      audio.onerror = () => { $('msg').textContent = 'The programme did not load. Check your signal and reload the page.'; };
      audio.src = 'programme.mp3';
    }
  }
  tick();
  update();
  load();
  if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
}
