/* 십자가로세로 카드 결제 화면 (support.html, 2026-12-31)
   - 금액·발급은 모두 서버(supabase/functions/crossero-pay)가 정한다. 이 파일의 값은 화면 표시용이다.
   - 주문은 결제창을 열기 전에 이 기기에 적어 두고, 새로고침하거나 결제 앱에서 돌아오면 이어서 확인한다.
   - 이용 코드·이름·이메일·휴대폰·주문번호는 통계(crsTrack)에 보내지 않는다. 통계의 거래 번호는 따로 만든 주문 ID다. */
(function () {
  'use strict';
  var box = document.getElementById('payBox');
  if (!box) return;
  var API = 'https://iorlddiciajmjczjrhxc.supabase.co/functions/v1/crossero-pay';
  var SDK = 'https://cdn.portone.io/v2/browser-sdk.js';
  var KEY = 'crs_pay_order', DAY = 86400000;
  var NOTE = { pass_d1: '24시간 · 인쇄 10회', pass_w7: '7일 · 인쇄 30회', pass_m1: '30일 · 인쇄 100회', pass_m3: '90일 · 인쇄 무제한' };
  var MAIL = '<a href="mailto:mandubird@naver.com">mandubird@naver.com</a>';
  var tester = '', products = [], enabled = false, busy = false;
  try { tester = sessionStorage.getItem('crs_pay_test') || ''; } catch (e) {}

  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function won(n) { return Number(n).toLocaleString('ko-KR') + '원'; }
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }
  function save(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); return !!load(); } catch (e) { return false; } }
  function api(body) {
    return fetch(API, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); });
  }
  function track(name, p) { try { if (window.crsTrack && !tester) window.crsTrack(name, p); } catch (e) {} }
  function item(o) {
    return { product: 'pass', item_id: o.product, value: o.amount, currency: 'KRW', method: 'card',
             items: [{ item_id: o.product, item_name: o.name, price: o.amount, quantity: 1 }] };
  }
  function withId(o) { var p = item(o); p.transaction_id = o.order_id; return p; }
  // 같은 주문의 같은 이벤트는 한 번만 보낸다.
  function once(o, name, p) {
    var s = load();
    if (!s || s.id !== o.payment_id) return;
    s.ev = s.ev || {};
    if (s.ev[name]) return;
    s.ev[name] = 1;
    if (save(s)) track(name, p);
  }

  var css = document.createElement('style');
  css.textContent = '#payBox{text-align:left;margin:28px 0 0;padding:20px 18px;border:2px solid #0073e6;border-radius:14px;background:#f9fbff;scroll-margin-top:70px}#payBox[hidden]{display:none}' +
    '#payBox h3{margin:0 0 6px;font-size:18px;color:#0b3d73}#payBox p{margin:6px 0;font-size:14.5px;line-height:1.7}#payBox .pg{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:14px 0 6px}' +
    '#payBox .pp{display:block;width:100%;padding:14px 10px;border:1px solid #bcd3f0;border-radius:12px;background:#fff;font:inherit;color:#1f2d3d;cursor:pointer;text-align:center}#payBox .pp:hover,#payBox .pp[aria-pressed=true]{border-color:#0073e6;background:#eef6ff}#payBox .pp[aria-pressed=true]{box-shadow:0 0 0 2px #0073e6}' +
    '#payBox .pp b,#payBox .pp strong,#payBox .pp span{display:block}#payBox .pp strong{font-size:19px;color:#0073e6;margin:2px 0}#payBox .pp span{font-size:12.5px;color:#556}#payBox .pp i{display:inline-block;margin-top:8px;font-style:normal;font-weight:700;font-size:13.5px;color:#0b5cad}' +
    '#payBox label.f{display:block;margin:10px 0 0;font-size:14px;font-weight:700}#payBox label.f input{display:block;width:100%;box-sizing:border-box;margin-top:4px;padding:11px 12px;border:1px solid #b9c4d0;border-radius:8px;font:inherit;font-size:16px;font-weight:400}' +
    '#payBox label.c{display:flex;gap:8px;align-items:flex-start;margin:14px 0;font-size:14px;line-height:1.6}#payBox label.c input{margin-top:4px;flex:none;width:18px;height:18px}#payBox .err{color:#b3202a;font-weight:700}#payBox .bt{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}' +
    '#payBox .code{display:block;margin:12px 0;padding:14px;border:2px dashed #0073e6;border-radius:10px;background:#fff;text-align:center;font-size:20px;font-weight:800;letter-spacing:.04em;word-break:break-all}#payBox .mini{font-size:13px;color:#556}#payBox button:disabled{opacity:.55;cursor:default}#payBox details{margin-top:14px;font-size:14px}#payBox summary{cursor:pointer;color:#0b5cad;font-weight:700;padding:6px 0}';
  document.head.appendChild(css);

  function show(html, focus) {
    box.innerHTML = html;
    box.hidden = false;
    if (focus) { box.tabIndex = -1; box.focus({ preventScroll: true }); box.scrollIntoView({ block: 'start' }); }
  }

  function recoverHtml(id) {
    var last = '';
    try { last = (load() || {}).id || localStorage.getItem('crs_pay_last') || ''; } catch (e) {}
    return '<details id="payRec"' + (id ? ' open' : '') + '><summary>카드로 결제했는데 코드를 잃어버렸어요</summary>' +
      '<p>주문번호와 결제할 때 쓴 이메일을 넣으면 코드를 다시 보여 드려요.</p>' +
      '<label class="f">주문번호<input id="recId" autocomplete="off" autocapitalize="characters" placeholder="CRS261231-…" value="' + esc(id || last) + '"></label>' +
      '<label class="f">이메일<input id="recMail" type="email" autocomplete="email"></label>' +
      '<p class="err" id="recErr" role="alert"></p><div class="bt"><button type="button" class="btn-sub" id="recGo">코드 다시 보기</button></div>' +
      '<p class="mini">주문번호를 모르시면 결제한 날짜와 금액을 적어 ' + MAIL + '로 알려 주세요.</p></details>';
  }
  function bindRecover() {
    if (!$('recGo')) return;
    $('recGo').onclick = function () {
      var b = this; b.disabled = true; $('recErr').textContent = '';
      api({ action: 'recover', payment_id: $('recId').value, email: $('recMail').value }).then(function (r) {
        b.disabled = false;
        if (r.ok) return result(r);
        $('recErr').textContent = r.reason === 'wait' ? '시도한 횟수가 많아요. 15분 뒤에 다시 해 주세요.'
          : r.reason === 'not_found' ? '주문번호와 이메일이 맞는 주문이 없어요. 다시 확인해 주세요.' : '지금 확인할 수 없어요. 잠시 뒤 다시 해 주세요.';
      }).catch(function () { b.disabled = false; $('recErr').textContent = '인터넷 연결을 확인하고 다시 해 주세요.'; });
    };
  }

  // 상품 고르기
  function shop(msg, focus) {
    if (!enabled) { box.hidden = true; return; }
    show('<h3>💳 카드로 바로 구매하기</h3><p>결제가 끝나면 이용 코드가 이 화면에 바로 나와요. 신청서는 쓰지 않아도 돼요.</p>' +
      (msg ? '<p class="err" role="alert">' + msg + '</p>' : '') +
      '<div class="pg">' + products.map(function (p) {
        return '<button type="button" class="pp" aria-pressed="false" data-p="' + esc(p.code) + '"><b>' + esc(p.name) + '</b><strong>' + won(p.amount) + '</strong><span>' + (NOTE[p.code] || '') + '</span><i>카드 결제 →</i></button>';
      }).join('') + '</div><form id="payForm" hidden></form>' + recoverHtml(), focus);
    bindRecover();
    box.querySelectorAll('.pp').forEach(function (b) {
      b.onclick = function () {
        box.querySelectorAll('.pp').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        form(products.filter(function (p) { return p.code === b.getAttribute('data-p'); })[0]);
      };
    });
  }

  function form(p) {
    var f = $('payForm'), old = {};
    ['payMail', 'payName', 'payTel'].forEach(function (i) { if ($(i)) old[i] = $(i).value; });
    f.hidden = false;
    f.innerHTML = '<label class="f">이메일<input id="payMail" type="email" autocomplete="email" required></label>' +
      '<label class="f">이름<input id="payName" autocomplete="name" maxlength="10" required></label>' +
      '<label class="f">휴대폰 번호<input id="payTel" type="tel" inputmode="numeric" autocomplete="tel" placeholder="01012345678" required></label>' +
      '<p class="mini">이름과 휴대폰 번호는 카드 결제창에 넘기는 데만 쓰고 저장하지 않아요. 이메일은 코드를 다시 찾을 때 본인 확인에 써요. <a href="/privacy.html" target="_blank" rel="noopener">개인정보처리방침</a></p>' +
      '<label class="c"><input type="checkbox" id="payOk"><span>코드를 쓰기 전에는 7일 안에 전액 환불되고, <b>쓰기 시작하면 환불이 제한된다</b>는 <a href="/terms.html#refund" target="_blank" rel="noopener">환불 안내</a>를 확인했고, 구매에 동의합니다.</span></label>' +
      '<p class="err" id="payErr" role="alert"></p><button class="btn-main" id="payGo" style="width:100%">' + esc(p.name) + ' ' + won(p.amount) + ' 결제하기</button>' +
      '<p class="mini">한 번만 결제되고 자동으로 다시 결제되지 않아요.</p>';
    Object.keys(old).forEach(function (i) { $(i).value = old[i]; });
    f.noValidate = true;
    f.onsubmit = function (e) { e.preventDefault(); pay(p); };
    f.scrollIntoView({ block: 'nearest' });
  }

  function sdk() {
    if (window.PortOne) return Promise.resolve();
    return new Promise(function (ok, no) {
      var s = document.createElement('script');
      s.src = SDK; s.onload = ok; s.onerror = function () { s.remove(); no(new Error('sdk')); };
      document.head.appendChild(s);
    });
  }

  var REASON = {
    email: '결제사 제한으로 @와 . 말고 다른 기호가 든 이메일은 쓸 수 없어요. 다른 이메일을 넣어 주세요.',
    agree: '환불 안내를 확인하고 동의해 주세요.',
    wait: '요청이 많아 잠시 멈췄어요. 15분 뒤에 다시 해 주세요.',
    closed: '지금은 카드 결제를 쓸 수 없어요. 무통장입금을 이용해 주세요.'
  };

  function pay(p) {
    if (busy) return;
    var err = $('payErr'), mail = $('payMail').value.trim(), name = $('payName').value.trim(), tel = $('payTel').value.replace(/\D/g, '');
    function bad(m, id) { err.textContent = m; if (id) $(id).focus(); }
    err.textContent = '';
    if (!/^\S+@\S+\.\S+$/.test(mail)) return bad('이메일을 확인해 주세요.', 'payMail');
    if (!name) return bad('이름을 넣어 주세요.', 'payName');
    if (!/^01\d{8,9}$/.test(tel)) return bad('휴대폰 번호를 확인해 주세요.', 'payTel');
    if (!$('payOk').checked) return bad(REASON.agree, 'payOk');
    busy = true; $('payGo').disabled = true; $('payGo').textContent = '결제창을 여는 중…';
    function stop(m) { busy = false; if ($('payGo')) { $('payGo').disabled = false; $('payGo').textContent = p.name + ' ' + won(p.amount) + ' 결제하기'; } if ($('payErr')) $('payErr').textContent = m || ''; }
    var token = Array.prototype.map.call(crypto.getRandomValues(new Uint8Array(32)), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
    var o;
    sdk().then(function () {
      return api({ action: 'create', product: p.code, email: mail, token: token, agree: true, tester: tester });
    }).then(function (r) {
      if (!r.ok) { stop(REASON[r.reason] || '주문을 만들지 못했어요. 잠시 뒤 다시 해 주세요.'); return; }
      o = r;
      // 결제창보다 먼저 적어 둬야 앱을 오가다 화면이 새로 열려도 이어서 확인할 수 있다.
      var last = load();
      if (last) try { localStorage.setItem('crs_pay_last', last.id); } catch (e) {}   // 새 주문을 시작해도 앞 주문번호는 찾을 수 있게
      if (!save({ id: o.payment_id, token: token, t: Date.now() })) { stop('이 브라우저가 저장을 막고 있어 결제를 시작하지 않았어요. 시크릿 모드를 끄거나 다른 브라우저로 열어 주세요.'); return; }
      track('checkout_start', withId(o));
      return window.PortOne.requestPayment({
        storeId: o.store_id, channelKey: o.channel_key, paymentId: o.payment_id,
        orderName: '십자가로세로 ' + o.name, totalAmount: o.amount, currency: 'KRW', payMethod: 'CARD',
        customer: { fullName: name, phoneNumber: tel, email: mail },
        redirectUrl: location.origin + '/pay-return.html'
      }).then(function (res) {
        busy = false;
        check(!!(res && res.code !== undefined), true);
      });
    }).catch(function () {
      // 결제창이 이미 열렸을 수 있으면 실제 결과를 서버에서 확인한다.
      if (o) { busy = false; check(false, true); } else stop('결제창을 열지 못했어요. 인터넷 연결을 확인하고 다시 해 주세요.');
    });
  }

  // 서버에 실제 결제 결과를 묻는다. failed = 결제창이 실패·닫힘을 알린 경우(그래도 서버 결과를 따른다).
  function check(failed, focus, n) {
    var s = load();
    if (!s) return shop('', focus);
    n = n || 0;
    if (!n && focus) show('<h3>결제 결과를 확인하고 있어요</h3><p role="status">잠시만 기다려 주세요. 화면을 닫아도 결제 내역은 남아 있어요.</p>', true);
    api({ action: 'confirm', payment_id: s.id, token: s.token }).then(function (r) {
      if (!r.ok) {
        if (r.reason === 'not_found') { localStorage.removeItem(KEY); return shop('', focus); }
        return retry();
      }
      if (r.state !== 'pending' && r.state !== 'failed') return result(r, focus);
      if (failed || r.state === 'failed') {
        once(r, 'payment_failed', withId(r));
        s = load(); s.off = 1; save(s);
        return shop(focus ? '결제가 완료되지 않았어요. 다시 시도하실 수 있어요.' : '', focus);
      }
      if (!focus) return shop('', false);
      if (n < 6) return setTimeout(function () { check(failed, focus, n + 1); }, 2500);
      retry();
    }).catch(retry);
    function retry() {
      if (!focus) return shop('', false);
      show('<h3>아직 결제 결과를 확인하지 못했어요</h3><p>카드 결제 문자를 받으셨다면 다시 결제하지 마시고 아래 버튼을 눌러 주세요. 결제가 확인되면 코드가 나와요.</p><p class="mini">주문번호 ' + esc(s.id) + '</p>' +
        '<div class="bt"><button type="button" class="btn-main" id="payAgain">다시 확인</button><button type="button" class="btn-sub" id="payBackShop">처음으로</button></div><p class="mini">계속 안 되면 주문번호를 ' + MAIL + '로 보내 주세요.</p>', true);
      $('payAgain').onclick = function () { check(false, true); };
      $('payBackShop').onclick = function () { shop('', true); };
    }
  }

  function result(r, focus) {
    var mine = load(); mine = mine && mine.id === r.payment_id ? mine : null;
    if (r.code) {
      once(r, 'payment_success', withId(r));
      once(r, 'purchase', withId(r));
      var used = null; try { used = JSON.parse(localStorage.getItem('crossero_donor') || 'null'); } catch (e) {}
      var on = used && used.code === r.code;
      show('<h3>🎉 ' + esc(r.name) + ' 결제가 끝났어요</h3><p>아래가 이용 코드예요. 다른 기기에서도 쓰려면 복사해 두세요.</p>' +
        '<span class="code" id="payCode">' + esc(r.code) + '</span><div class="bt"><button type="button" class="btn-sub" id="payCopy">코드 복사</button>' +
        (on ? '' : '<button type="button" class="btn-main" id="payUse">이 기기에서 사용 시작</button>') + '</div>' +
        '<p id="payMsg" role="status">' + (on ? '✅ 이 기기에서 이미 사용하고 있어요.' : '<b>사용 시작</b>을 누른 때부터 이용 기간이 시작돼요. 나중에 시작해도 괜찮아요.') + '</p>' +
        '<p class="mini">주문번호 ' + esc(r.payment_id) + ' · ' + won(r.amount) + '<br>코드를 잃어버렸을 때 주문번호와 이메일로 다시 찾을 수 있으니 이 화면을 캡처해 두세요. <a href="/terms.html#refund">환불 안내</a></p>' +
        '<div class="bt"><button type="button" class="btn-sub" id="payMore">다른 이용권 보기</button></div>', focus !== false);
      $('payCopy').onclick = function () {
        var b = this, done = function () { b.textContent = '복사했어요 ✓'; };
        var pick = function () { var g = document.createRange(); g.selectNodeContents($('payCode')); var x = getSelection(); x.removeAllRanges(); x.addRange(g); try { if (document.execCommand('copy')) done(); } catch (e) {} };
        if (navigator.clipboard) navigator.clipboard.writeText(r.code).then(done, pick); else pick();
      };
      $('payMore').onclick = function () { shop('', true); };
      if ($('payUse')) $('payUse').onclick = function () {
        var cur = typeof checkAuthStatus === 'function' && checkAuthStatus();
        if (cur && cur.code !== r.code && !confirm('이 기기에서 쓰고 있는 ' + cur.typeName + '이 새 이용권으로 바뀌어요. 바꿀까요?\n(예전 코드는 남은 기간 동안 다시 넣어 쓸 수 있어요.)')) return;
        var b = this; b.disabled = true;
        crsPassRedeem(r.code).then(function (res) {
          if (!res || !res.ok) {
            b.disabled = false;
            $('payMsg').textContent = res && res.reason === 'expired' ? '이용 기간이 끝난 코드예요.' : res && res.reason === 'wait' ? '코드 확인이 잠시 막혔어요. 15분 뒤에 다시 눌러 주세요.' : '코드를 확인하지 못했어요. 잠시 뒤 다시 눌러 주세요.';
            return;
          }
          crsPassStore(r.code, res);
          var back = crsPassBack();
          b.remove();
          $('payMsg').innerHTML = '✅ 사용을 시작했어요. ' + new Date(res.until).toLocaleString('ko-KR', { dateStyle: 'long', timeStyle: 'short' }) + '까지 쓸 수 있어요. <a class="btn-main" style="margin-top:8px" href="' + esc(back || '/list.html') + '">' + (back ? '보시던 화면으로 돌아가기' : '퍼즐 보러 가기') + ' →</a>';
        }).catch(function () { b.disabled = false; $('payMsg').textContent = '인터넷 연결을 확인하고 다시 눌러 주세요.'; });
      };
      return;
    }
    if (r.state === 'cancelled') {
      if (mine) once(r, 'refund', withId(r));
      if (mine && !focus) { localStorage.removeItem(KEY); return shop('', false); }
      show('<h3>결제가 취소된 주문이에요</h3><p>' + esc(r.name) + ' ' + won(r.amount) + ' 결제가 취소되어 이용 코드를 쓸 수 없어요. 카드사에 따라 취소가 며칠 뒤에 보일 수 있어요.</p><p class="mini">주문번호 ' + esc(r.payment_id) + '</p><div class="bt"><button type="button" class="btn-sub" id="payMore">확인</button></div>', focus !== false);
      if (mine) localStorage.removeItem(KEY);
      $('payMore').onclick = function () { shop('', true); };
      return;
    }
    if (r.state === 'pending' || r.state === 'failed') { shop('이 주문은 결제가 끝나지 않았어요.', true); return; }
    show('<h3>결제 내용을 직접 확인해야 해요</h3><p>결제 정보가 주문과 달라 코드를 자동으로 보내지 못했어요. 다시 결제하지 마시고 아래 주문번호를 ' + MAIL + '로 보내 주시면 확인해 드릴게요.</p><p><b>' + esc(r.payment_id) + '</b></p>', focus !== false);
  }

  // 시작: 서버가 열려 있는지 보고, 끝나지 않은 주문이 있으면 이어서 확인한다.
  var ret = null;
  try { ret = JSON.parse(sessionStorage.getItem('crs_pay_return') || 'null'); sessionStorage.removeItem('crs_pay_return'); } catch (e) {}
  var o0 = load();
  if (o0 && Date.now() - o0.t > 100 * DAY) { localStorage.removeItem(KEY); o0 = null; }

  if (ret) boot(function () {
    if (o0 && o0.id === ret.id) return check(ret.failed, true);
    // 결제 앱이 다른 브라우저로 돌아온 경우: 이 브라우저에는 주문 열쇠가 없으니 이메일로 확인한다.
    show('<h3>결제한 이메일을 넣어 주세요</h3><p>결제를 시작한 브라우저와 지금 브라우저가 달라요. 이메일을 확인하면 이용 코드가 나와요.</p>' + recoverHtml(ret.id), true);
    bindRecover();
  });
  else boot(function () {
    // 결제한 지 이틀 안이면 코드를 다시 펼쳐 주고, 그 뒤에는 환불 여부만 조용히 확인한다.
    if (o0 && !o0.off) return Date.now() - o0.t < 2 * DAY ? check(false, false) : later();
    shop('', false);
  });

  function later() {
    shop('', false);
    api({ action: 'confirm', payment_id: o0.id, token: o0.token }).then(function (r) {
      if (r.ok && r.state === 'cancelled') { once(r, 'refund', withId(r)); localStorage.removeItem(KEY); }
    }).catch(function () {});
  }
  function boot(next) {
    api({ action: 'status', tester: tester }).then(function (r) {
      enabled = !!(r.ok && r.enabled); products = r.products || [];
    }).catch(function () {}).then(next);
  }
})();
