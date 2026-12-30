/**
 * 십자가로세로 전역 인증 시스템 (auth.js)
 */

// 1. 현재 사용자 권한 상태 확인
function checkAuthStatus() {
    const data = localStorage.getItem('crossero_donor');
    if (!data) return null;

    try {
        const donor = JSON.parse(data);
        const now = new Date().getTime();

        // 기간 만료 체크
        if (now > donor.expiry) {
            localStorage.removeItem('crossero_donor');
            return null;
        }
        return donor;
    } catch (e) {
        return null;
    }
}

// 남은 이용 시간 문구 (만료를 재촉하지 않고 사실만 알려 준다)
function getRemainingText(user) {
    const ms = user.expiry - new Date().getTime();
    if (ms <= 0) return '이용 종료';
    const min = Math.floor(ms / 60000), hour = Math.floor(min / 60), day = Math.floor(hour / 24);
    if (day >= 2) return `남은 ${day}일`;
    if (hour >= 1) return `남은 ${hour}시간`;
    return `남은 ${Math.max(1, min)}분`;
}

// 2. 우측 하단 후원자 배지 UI 업데이트
function updatePremiumUI() {
    const user = checkAuthStatus();

    // 기존 배지가 있다면 일단 제거 (중복 방지)
    const existingBadge = document.getElementById('premium-badge');
    if (existingBadge) existingBadge.remove();

    if (user) {
        const badge = document.createElement('div');
        badge.id = "premium-badge";
        // 마스터 관리자인 경우와 일반 후원자 구분 표시 가능
        const printLabel = user.printCount === -1 ? "무제한" : `${user.printCount}회`;
        badge.innerHTML = `🙏 ${user.typeName} · ${getRemainingText(user)} (인쇄: ${printLabel})`;

        // 스타일 적용 (우측 하단 고정 — nav 메뉴 클릭을 가리지 않도록 상단 배치 지양)
        Object.assign(badge.style, {
            position: 'fixed',
            bottom: '15px',
            right: '15px',
            background: '#ffd700',
            color: '#000',
            padding: '6px 12px',
            borderRadius: '20px',
            fontSize: '12px',
            fontWeight: 'bold',
            zIndex: '9000',
            boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
            border: '1px solid #e6be00',
            pointerEvents: 'none'
        });

        document.body.appendChild(badge);
    }
}

// 3. 인쇄 수량 차감 로직
function deductPrintCount() {
    const user = checkAuthStatus();
    if (user && (user.printCount === -1 || user.printCount > 0)) {
        if (user.printCount !== -1) user.printCount -= 1;
        localStorage.setItem('crossero_donor', JSON.stringify(user));
        updatePremiumUI(); // UI 즉시 갱신
        return true;
    }
    return false;
}

// 페이지 로드 시 자동으로 배지 업데이트 실행
window.addEventListener('DOMContentLoaded', updatePremiumUI);

// 1. 이용권 코드 확인 — 서버(Supabase crossero 프로젝트)에서 한다 (2026-12-22)
// 코드 목록은 이 공개 파일에 두지 않는다. 서버에는 코드의 sha256 해시만 있다(supabase/crossero_passes.sql).
// 새 코드 발급: SQL 편집기에서 select crossero_pass_issue('M1');  (D1·W7·M1·M3·S1, 옛 상품 H6·Y1). 받은 사람 기록은 비공개 mandu-plans/tools/passes/issued.txt 에만.
// 기기 저장값(crossero_donor)은 지금처럼 쓰되, 하루에 한 번 서버에 다시 확인해 없는 코드면 지운다(손으로 만든 가짜 값 정리).
var CRS_PASS_API = { url: 'https://iorlddiciajmjczjrhxc.supabase.co', key: 'sb_publishable_YcU9bUP-k6yPsStKg403Tw_7KFU4P2s' };

function crsPassRedeem(code) {
    return fetch(CRS_PASS_API.url + '/rest/v1/rpc/crossero_pass_redeem', {
        method: 'POST',
        headers: { apikey: CRS_PASS_API.key, Authorization: 'Bearer ' + CRS_PASS_API.key, 'Content-Type': 'application/json' },
        body: JSON.stringify({ p_code: code })
    }).then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); });
}

// 코드 적용 뒤 보던 화면으로 돌아가기(2026-12-24).
// 이용권 안내(support.html)에 들어올 때 바로 앞 화면 주소를 이 기기에만 적어 두고(7일), 코드를 적용하면 그 화면으로 보낸다.
// 코드는 메일로 나중에 오므로 창을 닫았다 다시 와도 이어지게 localStorage에 둔다. 같은 사이트 주소만 받는다.
var CRS_BACK_KEY = 'crs_pass_back';

function crsSafeBack(u) {
    try {
        if (!u) return '';
        var x = new URL(u);
        if (x.origin !== location.origin || !/^https?:$/.test(x.protocol)) return '';
        // 홈·안내 문서는 '하던 화면'이 아니므로 적지 않는다(먼저 적어 둔 화면을 지우지 않게).
        if (/^\/((index|support|faq|terms|privacy|about|supporters|sponsor|editorial-policy)(\.html)?)?$/.test(x.pathname)) return '';
        ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) { x.searchParams.delete(k); });
        return x.origin + x.pathname + x.search;
    } catch (e) { return ''; }
}

function crsPassBack() {
    try {
        var b = JSON.parse(localStorage.getItem(CRS_BACK_KEY) || 'null');
        if (!b || !(Date.now() - b.t < 7 * 86400000)) return '';
        return crsSafeBack(b.u);
    } catch (e) { return ''; }
}

(function () {
    try {
        if (!/^\/support(\.html)?$/.test(location.pathname)) return;
        var u = crsSafeBack(document.referrer);
        if (u) localStorage.setItem(CRS_BACK_KEY, JSON.stringify({ u: u, t: Date.now() }));
    } catch (e) {}
})();

// 다른 창에서 코드를 적용하면 이 창의 이용권 표시도 바로 바꾼다.
window.addEventListener('storage', function (e) {
    if (e.key === 'crossero_donor') updatePremiumUI();
});

// 서버가 맞다고 한 코드를 이 기기에 저장한다('코드 적용' 버튼과 카드 결제 완료 화면 pay.js가 같이 쓴다).
function crsPassStore(code, res) {
    var now = Date.now();
    localStorage.setItem('crossero_donor', JSON.stringify({
        isPremium: true,
        code: code,
        kind: res.kind,              // D1·W7·M1·M3·H6·Y1·S1·ADM
        expiry: res.until,
        printCount: res.prints,      // -1 = 무제한 (play.html과 같은 이름)
        typeName: res.name,
        activatedAt: now,
        checkedAt: now
    }));
    // 구매 흐름 마지막 단계(코드 적용). 운영자 테스트 코드는 이 기기를 통계에서 빼고 기록하지 않는다.
    try { if (res.internal) localStorage.setItem('crs_internal', '1'); } catch (e) {}
    try { if (window.crsTrack && !res.internal) window.crsTrack('entitlement_activated', { product: 'pass', plan: res.kind }); } catch (e) {}
    updatePremiumUI();
}

/**
 * 이용권 코드 확인 및 저장 (support.html의 '코드 적용' 버튼)
 */
function checkDonationCode(inputCode) {
    var code = String(inputCode || '').replace(/\s/g, '').toUpperCase();
    var btn = document.querySelector('[onclick*="checkCode"]');
    if (btn) btn.disabled = true;
    crsPassRedeem(code).then(function (res) {
        if (btn) btn.disabled = false;
        if (!res || !res.ok) {
            if (res && res.reason === 'expired') alert("이용 기간이 끝난 코드입니다.");
            else if (res && res.reason === 'wait') alert("잘못 입력한 횟수가 많아 잠시 막혔어요. 15분 뒤에 다시 시도해 주세요.");
            else alert("유효하지 않은 코드입니다. 코드를 다시 확인해 주세요.");
            return;
        }
        crsPassStore(code, res);
        var printMsg = res.prints === -1 ? "무제한" : res.prints + "회";
        var back = crsPassBack();
        alert("인증 성공! [" + res.name + "]\n인쇄 가능 횟수: " + printMsg + (back ? "\n\n보시던 화면으로 돌아갑니다." : ""));
        try { localStorage.removeItem(CRS_BACK_KEY); } catch (e) {}
        window.location.href = back || "index.html";
    }).catch(function () {
        if (btn) btn.disabled = false;
        alert("지금 코드를 확인할 수 없어요. 인터넷 연결을 확인하고 잠시 뒤 다시 시도해 주세요.");
    });
}

// 하루 한 번 서버에 다시 확인: 서버에 없는 코드(가짜·끈 코드)면 지운다.
// 서버가 '기간 끝남'이라고 해도 기기에 저장된 끝날까지는 그대로 둔다(예전에 기기마다 기간을 계산하던 구매자 보호).
(function () {
    try {
        var raw = localStorage.getItem('crossero_donor');
        if (!raw) return;
        var d = JSON.parse(raw);
        if (!d || Date.now() > d.expiry) return;
        // 코드 없이 저장된 값은 이 사이트가 만든 적이 없는 값이라 지운다(2026-12-23).
        if (!d.code) {
            localStorage.removeItem('crossero_donor');
            if (typeof updatePremiumUI === 'function') updatePremiumUI();
            return;
        }
        // 확인 시각이 미래로 적혀 있으면 믿지 않고 다시 확인한다.
        if (d.checkedAt && d.checkedAt <= Date.now() && Date.now() - d.checkedAt < 86400000) return;
        crsPassRedeem(d.code).then(function (res) {
            if (res && res.reason === 'invalid') {
                localStorage.removeItem('crossero_donor');
                if (typeof updatePremiumUI === 'function') updatePremiumUI();
                return;
            }
            if (res && (res.ok || res.reason === 'expired')) {
                d.checkedAt = Date.now();
                if (res.kind) d.kind = res.kind;
                localStorage.setItem('crossero_donor', JSON.stringify(d));
            }
        }).catch(function () {});
    } catch (e) {}
})();
