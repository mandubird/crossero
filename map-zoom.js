/* 성경 지도 이미지 확대 보기: img.zoomable 을 누르면 전체 화면에서 두 손가락 확대·두 번 탭 확대·끌어서 이동.
   build_map_page.py, build_routes.py 가 이 파일을 불러옵니다. */
(function () {
  var imgs = document.querySelectorAll('img.zoomable');
  if (!imgs.length) return;
  var css = document.createElement('style');
  css.textContent =
    'img.zoomable{cursor:zoom-in}' +
    '.mz-hint{display:block;font-size:13px;color:#5b6b7f;margin:6px 2px 0;text-align:left}' +
    '.mz-ov{position:fixed;inset:0;z-index:100000;background:rgba(10,14,22,.94);display:flex;flex-direction:column}' +
    '.mz-bar{display:flex;gap:8px;justify-content:flex-end;align-items:center;padding:10px 12px;color:#dfe6ef;font-size:13px}' +
    '.mz-bar span{flex:1}' +
    '.mz-bar button{min-width:44px;min-height:44px;border:0;border-radius:22px;background:rgba(255,255,255,.16);color:#fff;font-size:20px;font-family:inherit;cursor:pointer}' +
    '.mz-sc{flex:1;overflow:auto;-webkit-overflow-scrolling:touch;touch-action:pan-x pan-y;display:flex}' +
    '.mz-sc img{flex:none;margin:auto;display:block;max-width:none!important;max-height:none!important;height:auto;user-select:none;-webkit-user-drag:none}';
  document.head.appendChild(css);

  var ov, sc, im, base = 1, scale = 1, opened = false;
  function fitWidth() { return Math.min(sc.clientWidth, (im.naturalWidth || 1200) * sc.clientHeight / (im.naturalHeight || 630)); }
  function setScale(s, cx, cy) {
    s = Math.max(1, Math.min(5, s));
    var r = sc.getBoundingClientRect();
    cx = cx == null ? r.width / 2 : cx - r.left; cy = cy == null ? r.height / 2 : cy - r.top;
    var px = (sc.scrollLeft + cx) / (im.offsetWidth || 1), py = (sc.scrollTop + cy) / (im.offsetHeight || 1);
    scale = s; im.style.width = Math.round(base * s) + 'px';
    sc.scrollLeft = px * im.offsetWidth - cx; sc.scrollTop = py * im.offsetHeight - cy;
  }
  function close(fromPop) {
    if (!opened) return; opened = false;
    ov.remove(); document.documentElement.style.overflow = '';
    if (!fromPop && history.state && history.state.mz) history.back();
  }
  function open(src, alt) {
    opened = true;
    ov = document.createElement('div'); ov.className = 'mz-ov'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-label', '지도 크게 보기');
    ov.innerHTML = '<div class="mz-bar"><span>두 손가락으로 벌리거나 두 번 눌러 확대</span><button type="button" data-z="-" aria-label="축소">－</button><button type="button" data-z="+" aria-label="확대">＋</button><button type="button" data-z="x" aria-label="닫기">✕</button></div><div class="mz-sc"><img alt=""></div>';
    sc = ov.querySelector('.mz-sc'); im = sc.querySelector('img'); im.alt = alt || '';
    document.body.appendChild(ov); document.documentElement.style.overflow = 'hidden';
    im.onload = function () { base = fitWidth(); setScale(1); };
    im.src = src;
    ov.querySelector('.mz-bar').onclick = function (e) {
      var z = e.target.getAttribute && e.target.getAttribute('data-z'); if (!z) return;
      if (z === 'x') close(); else setScale(scale * (z === '+' ? 1.6 : 1 / 1.6));
    };
    var last = 0;
    im.addEventListener('click', function (e) {
      var now = Date.now();
      if (now - last < 350 || e.detail === 2) { setScale(scale > 1.2 ? 1 : 2.5, e.clientX, e.clientY); last = 0; } else last = now;
    });
    sc.addEventListener('click', function (e) { if (e.target === sc && scale <= 1.01) close(); });
    var d0 = 0, s0 = 1;
    function dist(t) { var dx = t[0].clientX - t[1].clientX, dy = t[0].clientY - t[1].clientY; return Math.sqrt(dx * dx + dy * dy); }
    sc.addEventListener('touchstart', function (e) { if (e.touches.length === 2) { d0 = dist(e.touches); s0 = scale; } }, { passive: true });
    sc.addEventListener('touchmove', function (e) {
      if (e.touches.length === 2 && d0) { e.preventDefault(); setScale(s0 * dist(e.touches) / d0, (e.touches[0].clientX + e.touches[1].clientX) / 2, (e.touches[0].clientY + e.touches[1].clientY) / 2); }
    }, { passive: false });
    sc.addEventListener('touchend', function (e) { if (e.touches.length < 2) d0 = 0; });
    sc.addEventListener('wheel', function (e) { if (e.ctrlKey) { e.preventDefault(); setScale(scale * (e.deltaY < 0 ? 1.15 : 1 / 1.15), e.clientX, e.clientY); } }, { passive: false });
    try { history.pushState({ mz: 1 }, ''); } catch (x) {}
    if (window.crsTrack) window.crsTrack('map_zoom', { src: src.split('/').pop() });
  }
  window.addEventListener('popstate', function () { close(true); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  window.addEventListener('resize', function () { if (opened) { base = fitWidth(); setScale(scale); } });
  [].forEach.call(imgs, function (img) {
    img.setAttribute('tabindex', '0'); img.setAttribute('role', 'button');
    img.setAttribute('aria-label', (img.alt || '지도') + ' - 크게 보기');
    var hint = document.createElement('span'); hint.className = 'mz-hint'; hint.textContent = '🔍 지도를 누르면 크게 볼 수 있어요';
    img.insertAdjacentElement('afterend', hint);
    function go() { open(img.currentSrc || img.src, img.alt); }
    img.addEventListener('click', go);
    img.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
})();
