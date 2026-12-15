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

// 1. 후원 코드 데이터 정의
// 사용한 코드는 뒤에 // [발송] 날짜 메모 추가 (예: "CRS-W7-SGJQ", // [발송] 2026-08-07)
// ※ 주석 처리하면 코드가 비활성화됩니다. 발송 메모만 추가하고 코드는 유지하세요.

const VALID_CODES_D1 = [
  "CRS-D1-X3G6",  // [발송] 2026-09-03 최현주
  "CRS-D1-FHVX",  // [발송] 2026-10-30 송예원
  "CRS-D1-6KST",
  "CRS-D1-9SGZ",
  "CRS-D1-Q6SF",
  "CRS-D1-GN6R",
  "CRS-D1-AR6D",
  "CRS-D1-NBX4",
  "CRS-D1-UA69",
  "CRS-D1-3MSF",
  "CRS-D1-RFXZ",
  "CRS-D1-RUK5",
  "CRS-D1-T9FN",
  "CRS-D1-7NB5",
  "CRS-D1-W3CG",
  "CRS-D1-MZB7",
]; // 1일권

const VALID_CODES_D7 = [
  "CRS-W7-SGJQ",  // [발송] 2026-08-07
  "CRS-W7-9WRF",  // [발송] 2026-08-07 강*미
  "CRS-W7-8DCV",  // [발송] 2026-08-09 김다비다
  "CRS-W7-CR93",
  "CRS-W7-928D",
  "CRS-W7-NE3X",
  "CRS-W7-4DGY",
  "CRS-W7-PCEU",
  "CRS-W7-JEVF",
  "CRS-W7-95CH",
  "CRS-W7-B4RY",
  "CRS-W7-P487",
  "CRS-W7-7J68",
  "CRS-W7-Y4KM",
  "CRS-W7-5SJW",
  "CRS-W7-6ENQ",
  "CRS-W7-T8VG",
  "CRS-W7-JAX4",
  "CRS-W7-Y53J",
  "CRS-W7-TS6H",
]; // 7일권

const VALID_CODES_M1 = [
  "CRS-M1-JZ9B",  // [관리자 테스트용] 민규 사용
  "CRS-M1-RUPT",  // [발송] 2026-12-03 임이랑
  "CRS-M1-GYWE",  // [발송] 2026-12-06 남도교회 다드림청년부
  "CRS-M1-M3WZ",  // [발송] 2026-12-07 신철웅
  "CRS-M1-XRTY",
  "CRS-M1-49JY",
  "CRS-M1-2QHB",
  "CRS-M1-YCUF",
  "CRS-M1-AFVD",
  "CRS-M1-XY7B",
  "CRS-M1-5EK6",
  "CRS-M1-RESV",
  "CRS-M1-2FBY",
  "CRS-M1-UQRN",
  "CRS-M1-N4ZQ",
  "CRS-M1-MCZF",
  "CRS-M1-ESNA",
  "CRS-M1-FR26",
  "CRS-M1-SGK7",
  "CRS-M1-VPMS",
  "CRS-M1-EZC5",
]; // 1개월권

// 6개월권·1년권: 발급한 코드만 아래에 적는다. 이용 기간은 '입력한 날'이 아니라 '발급일'부터 계산한다.
// 형식: "CRS-H6-XXXX": "YYYY-MM-DD",  // [발송] 이름   (1년권은 CRS-Y1-XXXX)
// 성탄~설 절기팩은 CRS-S1-XXXX (발급일과 상관없이 LONG_PASS의 until 날짜까지)
// [주의/Claude 전달] 2026-12-15 ChatGPT(GPT)가 염세은님 신청 건으로 임의 생성·발급한 코드.
// 코드: CRS-S1-R8VK
// 현재 auth.js는 공개 저장소의 클라이언트 JS이므로 이 코드와 발급 목록이 외부에 노출될 위험이 있음.
// 보안 개선 시 발급 코드를 서버 측 비공개 환경변수/DB로 이전하고, 클라이언트에는 검증 결과만 전달하도록 변경할 것.
// 이전 작업 전까지 이 코드를 삭제하거나 비활성화하지 말 것(구매자 이용에 영향). 추가 발급도 공개 JS에 코드를 계속 쌓지 않도록 서버 인증 전환을 우선 검토.
const ISSUED_LONG_CODES = {
  // [발급 완료 · 교사용 올인원 제공] 2026-12-15 염세은님. S1 기능 이용 코드이며 E1 스티커 코드와 한 쌍으로 안내함.
  // ChatGPT(GPT)가 임의 발급. 주의: auth.js는 공개 클라이언트 JS이므로 이 코드는 저장소를 보는 누구나 확인할 수 있음.
  // 보안 위험을 줄이려면 코드 검증을 서버 측 비공개 인증으로 이전할 것. 기존 코드 형식/검증 흐름은 여기서 변경하지 않음.
  "CRS-S1-R8VK": "2026-12-15", // [권한 등록 완료] 2026-12-15 염세은님 / ChatGPT 임의 발급 (이메일 안내 발송은 별도)
};
const LONG_PASS = {
  "CRS-H6-": { days: 180, name: "6개월 이용권" },
  "CRS-Y1-": { days: 365, name: "1년 이용권" },
  "CRS-S1-": { until: "2027-02-08", name: "성탄~설 교회 절기팩" }, // 끝나는 날이 정해진 절기팩 (/church-pack/)
};

/**
 * 후원 코드 검증 및 데이터 저장 함수
 */
function checkDonationCode(inputCode) {
    const now = new Date();
    let expiryDate = new Date();
    let printCount = 0;
    let typeName = "";

    // [수정] 마스터 코드는 제거하고 리스트 기반으로만 검증합니다.

    // 1. 1일권 (24시간, 10회 인쇄)
    if (VALID_CODES_D1.includes(inputCode)) {
        expiryDate.setHours(now.getHours() + 24);
        printCount = 10;
        typeName = "1일 이용권";
    }
    // 2. 7일권 (7일, 30회 인쇄) - 누락되었던 D7 리스트 검증 추가
    else if (VALID_CODES_D7.includes(inputCode)) {
        expiryDate.setDate(now.getDate() + 7);
        printCount = 30; 
        typeName = "7일 이용권";
    }
    // 3. 1개월권 (30일, 100회 인쇄)
    else if (VALID_CODES_M1.includes(inputCode)) {
        expiryDate.setDate(now.getDate() + 30);
        printCount = 100;
        typeName = "1개월 이용권";
    }
    // 4. 6개월권·1년권 (발급일 기준, 무제한 인쇄)
    else if (Object.prototype.hasOwnProperty.call(ISSUED_LONG_CODES, inputCode) && LONG_PASS[inputCode.slice(0, 7)]) {
        const plan = LONG_PASS[inputCode.slice(0, 7)];
        const issued = new Date(ISSUED_LONG_CODES[inputCode] + "T00:00:00+09:00").getTime();
        const end = plan.until ? new Date(plan.until + "T00:00:00+09:00").getTime() + 86400000 // 절기팩: 정해진 날 자정까지
                                : issued + (plan.days + 1) * 86400000; // 마지막 날 자정까지
        if (now.getTime() >= end) {
            alert("이용 기간이 끝난 코드입니다.");
            return;
        }
        expiryDate = new Date(end);
        printCount = -1;
        typeName = plan.name;
    }
    else {
        alert("유효하지 않은 코드입니다. 코드를 다시 확인해 주세요.");
        return;
    }

    // 2. localStorage 저장 데이터 생성
    const donorInfo = {
        isPremium: true,
        code: inputCode,
        expiry: expiryDate.getTime(),
        printCount: printCount,   // ⭐ remainingPrints → printCount 통일 (play.html과 일치)
        typeName: typeName,
        activatedAt: now.getTime()
    };

    // 로컬 스토리지 저장 (기존 supportData와 이름을 맞추려면 'supportData'로 변경 가능)
    localStorage.setItem('crossero_donor', JSON.stringify(donorInfo));
    
    const printMsg = printCount === -1 ? "무제한" : `${printCount}회`;
    alert(`인증 성공! [${typeName}]\n인쇄 가능 횟수: ${printMsg}`);
    
    // 메인 페이지 또는 플레이 페이지로 이동
    window.location.href = "index.html"; 
}