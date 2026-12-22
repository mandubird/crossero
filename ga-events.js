/* 십자가로세로 GA4 이벤트 헬퍼 — gtag가 없어도 에러 없이 무시됨 */
(function () {
  // 운영자·테스트 기기는 집계에서 뺀다: 주소 끝에 ?internal=1 을 한 번 붙여 열면 이 기기는 기록 안 함(?internal=0 으로 해제).
  // 관리자 테스트 이용권 코드를 넣은 기기도 자동으로 뺀다(auth.js).
  var INTERNAL = false;
  try {
    var q = new URLSearchParams(location.search).get('internal');
    if (q === '1') localStorage.setItem('crs_internal', '1');
    if (q === '0') localStorage.removeItem('crs_internal');
    INTERNAL = localStorage.getItem('crs_internal') === '1';
  } catch (e) {}
  try { if (INTERNAL && typeof window.clarity === 'function') window.clarity('set', 'internal', '1'); } catch (e) {}

  // 한 번의 행동 = GA4 이벤트 1번 + Clarity 이벤트 1번(서로 다른 도구라 중복 아님).
  // 다른 파일에서 gtag('event')나 clarity('event')를 따로 부르지 말고 이 함수만 쓴다(2026-12-22).
  function track(name, params) {
    if (INTERNAL) return;
    try {
      if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
    } catch (e) {}
    try {
      if (typeof window.clarity === 'function') window.clarity('event', name);
    } catch (e) {}
  }
  window.crsTrack = track;

  // 구매 흐름 추적(2026-12-22): 상품 보기 → 신청 시작 → 코드 적용. 입금·코드 발송은 사이트 밖이라 신청서·issued.txt로 대조.
  var PRODUCTS = {
    '/teachers/coloring/': 'coloring',
    '/teachers/stickers/easter/': 'easter_pack',
    '/church-pack/': 'church_pack',
    '/support.html': 'pass',
    '/support': 'pass'
  };
  var PRODUCT = PRODUCTS[location.pathname] || '';
  window.crsProduct = PRODUCT;
  if (PRODUCT) track('product_view', { product: PRODUCT, page_path: location.pathname });
  function isForm(href) { return /^https:\/\/(docs\.google\.com\/forms|forms\.gle)\//.test(href || ''); }

  // data-ga="이벤트명" [data-ga-label="..."] 가진 요소 클릭 자동 추적
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (a && isForm(a.href)) track('checkout_start', { product: PRODUCT || 'unknown', page_path: location.pathname });
    var el = e.target.closest && e.target.closest('[data-ga]');
    if (!el) return;
    track(el.getAttribute('data-ga'), {
      label: el.getAttribute('data-ga-label') || '',
      page_path: location.pathname
    });
  }, true);

  // 퍼즐 시작/완료 추적 (play.html에서 호출)
  var started = false, completed = false;
  window.crsResetTrack = function () { started = false; completed = false; };

  window.crsTrackProgress = function (grid, solution) {
    var id = new URLSearchParams(location.search).get('id') || 'unknown';
    if (!started) {
      started = true;
      track('puzzle_start', { puzzle_id: id });
    }
    if (completed || !grid || !solution) return;
    var total = 0, correct = 0;
    for (var y = 0; y < solution.length; y++) {
      for (var x = 0; x < solution[y].length; x++) {
        if (solution[y][x] !== null) {
          total++;
          if (grid[y][x] === solution[y][x]) correct++;
        }
      }
    }
    if (total > 0 && correct === total) {
      completed = true;
      track('puzzle_complete', { puzzle_id: id });
      try { window.dispatchEvent(new Event('crs-puzzle-complete')); } catch (e) {}
    }
  };
})();
