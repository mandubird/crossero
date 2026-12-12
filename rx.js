/* 한 번 눌러 남기는 반응(공감) 버튼 — 십자가로세로·오호플 공용 (같은 파일을 두 저장소에 둠)
   설계: docs/REACTIONS.md
   페이지에 필요한 것:
     <script>window.RX_CFG={url:'https://xxx.supabase.co',key:'공개키',pre:'crossero_rx',site:'crs'}</script>
     <div class="rx" data-item="p:/경로" data-set="teach"></div>   ← 버튼이 그려질 자리(여러 개 가능)
     <script src="/rx.js" defer></script>
   - 자유 글 입력 없음. 정해진 반응만. 한 기기는 한 콘텐츠에 하나(다시 누르면 취소, 다른 걸 누르면 바뀜).
   - 숫자는 서버에 실제로 쌓인 것만 보여 준다. 서버 함수가 아직 없으면 버튼 줄을 숨긴다.
   - 주소 뒤에 ?rxdemo=1 을 붙이면 서버 없이 이 기기 안에서만 눌러 볼 수 있는 미리보기 모드(저장 안 됨). */
(function () {
  var C = window.RX_CFG || {};
  var SETS = {
    // 십자가로세로
    puzzle: ['이 퍼즐 어땠어요?', [['fun', '🧩', '재밌어요'], ['use', '🙌', '수업에 쓸게요'], ['grace', '🙏', '은혜로워요']]],
    learn: ['이 내용 어땠어요?', [['new', '💡', '새로 알았어요'], ['help', '👍', '도움이 돼요'], ['grace', '🙏', '은혜로워요']]],
    word: ['이 말씀 어땠어요?', [['amen', '🙏', '아멘'], ['heart', '❤️', '마음에 와닿아요'], ['share', '💌', '나누고 싶어요']]],
    teach: ['이 자료 어땠어요?', [['useful', '👍', '유용해요'], ['use', '🙌', '우리 교회도 쓸게요'], ['share', '💌', '나누고 싶어요']]],
    greet: ['', [['like', '❤️', '마음에 들어요'], ['warm', '😊', '따뜻해요'], ['useful', '👍', '유용해요']]],
    greetf: ['', [['amen', '🙏', '아멘'], ['heart', '❤️', '마음에 와닿아요'], ['warm', '😊', '따뜻해요']]],
    // 오호플
    work: ['이 작품 어땠어요?', [['fun', '😆', '재밌어요'], ['wow', '😮', '신기해요'], ['useful', '👍', '유용해요'], ['share', '📣', '친구한테 보여줄래요']]],
    note: ['이 글 어땠어요?', [['help', '👍', '도움이 됐어요'], ['new', '😮', '몰랐던 곳이에요'], ['go', '🎮', '해 보러 갈래요']]]
  };
  var DEMO = /[?&]rxdemo=1/.test(location.search);
  var LS = (C.site || 'rx') + '_rx', LSD = (C.site || 'rx') + '_dev';
  function ls(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || 'null'); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }
  var dev = ls(LSD);
  if (typeof dev !== 'string' || !/^[a-z0-9]{8,40}$/.test(dev)) { dev = (Math.random().toString(36).slice(2, 12) + Date.now().toString(36)).replace(/[^a-z0-9]/g, '').slice(0, 24); ls(LSD, dev); }
  var mine = ls(LS) || {}; if (typeof mine !== 'object') mine = {};
  var counts = {};          // item -> {kind: n, copy: n}
  var ok = false;

  function rpc(fn, body) {
    return fetch(C.url + '/rest/v1/rpc/' + C.pre + '_' + fn, {
      method: 'POST', headers: { apikey: C.key, Authorization: 'Bearer ' + C.key, 'Content-Type': 'application/json' }, body: JSON.stringify(body)
    }).then(function (r) { if (!r.ok) { var e = new Error('http ' + r.status); e.status = r.status; throw e; } return r.status === 204 ? null : r.text().then(function (t) { return t ? JSON.parse(t) : null; }); });
  }
  function track(kind, item) {
    try { if (window.crsTrack) window.crsTrack('rx_' + kind, { label: item, page_path: location.pathname }); } catch (e) {}
    try { if (typeof window.clarity === 'function') window.clarity('event', 'rx_' + kind); } catch (e) {}
  }

  var css = '.rx{margin:22px auto 6px;max-width:820px;padding:14px 16px;border:1px solid var(--line,#dbe6f3);border-radius:14px;background:var(--card,#fff)}' +
    '.rx[hidden]{display:none!important}.rx h3{margin:0 0 10px;font-size:15px}.rx-row{display:flex;flex-wrap:wrap;gap:8px}' +
    '.rx button{display:inline-flex;align-items:center;gap:5px;min-height:40px;padding:6px 12px;border:1px solid var(--line,#cfdcec);border-radius:999px;background:transparent;color:inherit;font:inherit;font-size:14px;cursor:pointer;transition:background .15s,border-color .15s}' +
    '.rx button:hover{border-color:var(--accent,#0073e6)}.rx button[aria-pressed=true]{background:var(--rx-on,#e8f1fc);border-color:var(--accent,#0073e6);font-weight:700}' +
    '.rx button b{font-weight:700;color:var(--accent,#0073e6)}.rx-msg{min-height:18px;margin:8px 0 0;font-size:13px;color:var(--muted,#5a6b80)}' +
    '.rx-sm{margin:8px 0 0;padding:0;border:0;background:none;max-width:none}.rx-sm .rx-row{gap:6px}.rx-sm button{min-height:34px;padding:4px 10px;font-size:13px}.rx-sm .rx-msg{min-height:0;margin:4px 0 0;font-size:12px}' +
    '.rx-cp{font-size:12px;color:var(--muted,#5a6b80);align-self:center;margin-left:2px}.rx-demo{font-size:12px;color:#9a5a12;margin:6px 0 0}' +
    '.rx-sort{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin:0 0 10px;font-size:13px;color:var(--muted,#5a6b80)}.rx-sort button{border:1px solid var(--line,#cfdcec);background:transparent;border-radius:999px;padding:6px 12px;font:inherit;font-size:13px;cursor:pointer;min-height:34px;color:inherit}.rx-sort button[aria-pressed=true]{background:var(--accent,#0073e6);border-color:var(--accent,#0073e6);color:#fff}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var boxes = [].slice.call(document.querySelectorAll('.rx[data-item][data-set]'));
  if (!boxes.length || (!C.url && !DEMO)) return;

  function total(item) { var c = counts[item] || {}, t = 0; for (var k in c) if (k !== 'copy') t += c[k]; return t; }
  function score(item) { var c = counts[item] || {}; return total(item) + (c.copy || 0); }

  function draw(box) {
    var item = box.getAttribute('data-item'), set = SETS[box.getAttribute('data-set')]; if (!set) return;
    var c = counts[item] || {}, me = mine[item] || '';
    if (!box.firstChild) {
      if (set[0] && !box.classList.contains('rx-sm')) { var h = document.createElement('h3'); h.textContent = set[0] + ' 한 번 눌러 알려 주세요'; box.appendChild(h); }
      var row = document.createElement('div'); row.className = 'rx-row'; box.appendChild(row);
      set[1].forEach(function (k) {
        var b = document.createElement('button'); b.type = 'button'; b.setAttribute('data-k', k[0]);
        b.appendChild(document.createTextNode(k[1] + ' ' + k[2] + ' ')); b.appendChild(document.createElement('b'));
        b.addEventListener('click', function (e) { e.stopPropagation(); press(box, k[0]); });
        row.appendChild(b);
      });
      var cp = document.createElement('span'); cp.className = 'rx-cp'; row.appendChild(cp);
      var m = document.createElement('p'); m.className = 'rx-msg'; m.setAttribute('aria-live', 'polite'); box.appendChild(m);
      if (DEMO) { var d = document.createElement('p'); d.className = 'rx-demo'; d.textContent = '미리보기 모드: 이 기기에서만 보이고 저장되지 않아요'; box.appendChild(d); }
    }
    [].forEach.call(box.querySelectorAll('button[data-k]'), function (b) {
      var k = b.getAttribute('data-k'), n = c[k] || 0;
      b.setAttribute('aria-pressed', me === k ? 'true' : 'false');
      b.lastChild.textContent = n ? String(n) : '';
    });
    var cpn = c.copy || 0, cpe = box.querySelector('.rx-cp'); if (cpe) cpe.textContent = cpn ? '📋 ' + cpn + '번 복사됨' : '';
    box.hidden = false;
  }
  function drawItem(item) { boxes.forEach(function (b) { if (b.getAttribute('data-item') === item) draw(b); }); }
  function say(box, t) { var m = box.querySelector('.rx-msg'); if (!m) return; m.textContent = t; clearTimeout(m._t); m._t = setTimeout(function () { m.textContent = ''; }, 2600); }

  var busy = {};
  function press(box, k) {
    var item = box.getAttribute('data-item'); if (busy[item]) return;
    var before = mine[item] || '', next = before === k ? '' : k;
    var c = counts[item] = counts[item] || {}, keep = JSON.parse(JSON.stringify(c));
    if (before) c[before] = Math.max(0, (c[before] || 0) - 1);
    if (next) c[next] = (c[next] || 0) + 1;
    if (next) mine[item] = next; else delete mine[item];
    ls(LS, mine); drawItem(item);
    say(box, next ? '고마워요! 반응이 쌓였어요' : '반응을 취소했어요');
    track(next ? 'set' : 'cancel', item);
    if (DEMO) return;
    busy[item] = true;
    rpc('set', { p_item: item, p_kind: next, p_device: dev }).then(function (res) {
      var cp = (counts[item] || {}).copy; counts[item] = res || {}; if (cp) counts[item].copy = cp; drawItem(item);
    }).catch(function (e) {
      counts[item] = keep; if (before) mine[item] = before; else delete mine[item]; ls(LS, mine); drawItem(item);
      say(box, e.status === 400 ? '잠시 뒤 다시 눌러 주세요' : '지금은 저장이 안 돼요. 잠시 뒤 다시 눌러 주세요');
    }).then(function () { busy[item] = false; });
  }

  // 복사 수 (인사말 문구 등에서 부름)
  window.rxCopy = function (item) {
    if (!item) return;
    var c = counts[item] = counts[item] || {}; c.copy = (c.copy || 0) + 1; drawItem(item);
    if (!DEMO && ok) rpc('copy_add', { p_item: item, p_device: dev }).catch(function () {});
  };

  // 많이 쓴 순 정렬: data-rx-sort 가 붙은 목록(카드마다 .rx 가 있음)
  function sorters() {
    [].forEach.call(document.querySelectorAll('[data-rx-sort]'), function (list) {
      if (list.previousElementSibling && list.previousElementSibling.className === 'rx-sort') return;
      var cards = [].slice.call(list.children).filter(function (el) { return el.querySelector && el.querySelector('.rx[data-item]'); });
      if (cards.length < 4) return;
      cards.forEach(function (el, i) { el.setAttribute('data-rx-i', i); });
      var bar = document.createElement('div'); bar.className = 'rx-sort';
      bar.appendChild(document.createTextNode('순서'));
      [['base', '기본 순'], ['top', '많이 쓴 문구 순']].forEach(function (o, j) {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = o[1]; b.setAttribute('aria-pressed', j ? 'false' : 'true');
        b.addEventListener('click', function () {
          [].forEach.call(bar.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
          var arr = [].slice.call(list.children).filter(function (el) { return el.hasAttribute('data-rx-i'); });
          var sc = function (el) { return score(el.querySelector('.rx[data-item]').getAttribute('data-item')); };
          arr.sort(function (a, z) { return o[0] === 'top' ? (sc(z) - sc(a)) || (a.getAttribute('data-rx-i') - z.getAttribute('data-rx-i')) : a.getAttribute('data-rx-i') - z.getAttribute('data-rx-i'); });
          arr.forEach(function (el) { list.appendChild(el); });
          var anyScore = arr.some(function (el) { return sc(el) > 0; });
          hint.textContent = o[0] === 'top' ? (anyScore ? '반응과 복사가 많은 문구부터 보여요' : '아직 반응이 적어서 기본 순서와 거의 같아요') : '';
          track('sort_' + o[0], location.pathname);
        });
        bar.appendChild(b);
      });
      var hint = document.createElement('span'); bar.appendChild(hint);
      list.parentNode.insertBefore(bar, list);
    });
  }

  function start() {
    if (DEMO) { boxes.forEach(function (b) { var it = b.getAttribute('data-item'); if (mine[it]) { (counts[it] = counts[it] || {})[mine[it]] = 1; } draw(b); }); sorters(); return; }
    var items = []; boxes.forEach(function (b) { var it = b.getAttribute('data-item'); if (items.indexOf(it) < 0) items.push(it); });
    var chunks = []; for (var i = 0; i < items.length; i += 400) chunks.push(items.slice(i, i + 400));
    Promise.all(chunks.map(function (ch) { return rpc('counts', { p_items: ch }); })).then(function (rs) {
      ok = true;
      rs.forEach(function (rows) { (rows || []).forEach(function (r) { var cc = counts[r.item] = counts[r.item] || {}; cc[r.kind] = (cc[r.kind] || 0) + (Number(r.n) || 0); }); });
      boxes.forEach(draw); sorters();
    }).catch(function () { boxes.forEach(function (b) { b.hidden = true; }); });   // 서버 준비 전이거나 연결 실패: 조용히 숨김
  }
  if ('requestIdleCallback' in window) requestIdleCallback(start, { timeout: 1500 }); else setTimeout(start, 300);
})();
