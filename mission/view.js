/* 선교 QR 안내 페이지 공용 코드 (만들기 화면 미리보기 + /mission/v/ 보기 화면이 함께 씀)
   내용은 서버에 저장하지 않고 주소의 # 뒤에 압축해서 넣는다. # 뒤는 서버로 전송되지 않는다. */
(function (w) {
  var L = {
    ko: { name: '한국어', about: '우리를 소개합니다', msg: '전하고 싶은 말', verse: '성경 말씀', sched: '일정', more: '더 보기', contact: '연락처', scan: 'QR을 찍어 보세요',
      hello: '안녕하세요! 한국에서 온 팀이에요.', intro: '함께 노래하고 놀며 좋은 시간을 보내고 싶어서 왔어요. 반갑게 맞아 주셔서 고맙습니다.' },
    en: { name: 'English', about: 'About us', msg: 'Our message', verse: 'From the Bible', sched: 'Schedule', more: 'More', contact: 'Contact', scan: 'Scan me',
      hello: 'Hello! We are a team from Korea.', intro: 'We came to sing, play games and spend time with you. Thank you for welcoming us!' },
    ja: { name: '日本語', about: '私たちについて', msg: 'メッセージ', verse: '聖書のことば', sched: 'スケジュール', more: 'もっと見る', contact: '連絡先', scan: 'QRコードを読み取ってください',
      hello: 'こんにちは!韓国から来たチームです。', intro: '皆さんと一緒に歌ったり遊んだりして、楽しい時間を過ごしたいと思って来ました。温かく迎えてくださってありがとうございます。' },
    zh: { name: '中文(简体)', about: '关于我们', msg: '我们想说的话', verse: '圣经经文', sched: '日程', more: '更多', contact: '联系方式', scan: '请扫描二维码',
      hello: '你好!我们是来自韩国的团队。', intro: '我们来和大家一起唱歌、做游戏,一起度过美好的时光。谢谢你们的欢迎!' },
    es: { name: 'Español', about: 'Quiénes somos', msg: 'Nuestro mensaje', verse: 'De la Biblia', sched: 'Programa', more: 'Más', contact: 'Contacto', scan: 'Escanéame',
      hello: '¡Hola! Somos un equipo de Corea.', intro: 'Vinimos para cantar, jugar y pasar tiempo con ustedes. ¡Gracias por recibirnos!' },
    vi: { name: 'Tiếng Việt', about: 'Về chúng tôi', msg: 'Lời nhắn', verse: 'Lời Kinh Thánh', sched: 'Lịch trình', more: 'Xem thêm', contact: 'Liên hệ', scan: 'Quét mã QR',
      hello: 'Xin chào! Chúng tôi là một nhóm đến từ Hàn Quốc.', intro: 'Chúng tôi đến để cùng hát, cùng chơi và có khoảng thời gian vui vẻ với các bạn. Cảm ơn các bạn đã chào đón chúng tôi!' },
    th: { name: 'ไทย', about: 'เกี่ยวกับเรา', msg: 'ข้อความจากเรา', verse: 'พระคัมภีร์', sched: 'กำหนดการ', more: 'ดูเพิ่มเติม', contact: 'ติดต่อ', scan: 'สแกน QR',
      hello: 'สวัสดี! พวกเราเป็นทีมจากประเทศเกาหลี', intro: 'พวกเรามาเพื่อร้องเพลง เล่นเกม และใช้เวลาดีๆ ร่วมกับทุกคน ขอบคุณที่ต้อนรับพวกเรา!' },
    id: { name: 'Bahasa Indonesia', about: 'Tentang kami', msg: 'Pesan kami', verse: 'Firman Tuhan', sched: 'Jadwal', more: 'Selengkapnya', contact: 'Kontak', scan: 'Pindai QR',
      hello: 'Halo! Kami adalah tim dari Korea.', intro: 'Kami datang untuk bernyanyi, bermain, dan menghabiskan waktu bersama kalian. Terima kasih sudah menyambut kami!' },
    fil: { name: 'Filipino', about: 'Tungkol sa amin', msg: 'Ang aming mensahe', verse: 'Mula sa Bibliya', sched: 'Iskedyul', more: 'Higit pa', contact: 'Makipag-ugnayan', scan: 'I-scan ang QR',
      hello: 'Kumusta! Kami ay isang grupo mula sa Korea.', intro: 'Pumunta kami para kumanta, maglaro, at makasama kayo. Salamat sa pagtanggap sa amin!' },
    mn: { name: 'Монгол', about: 'Бидний тухай', msg: 'Бидний захиас', verse: 'Библийн үг', sched: 'Хуваарь', more: 'Дэлгэрэнгүй', contact: 'Холбоо барих', scan: 'QR кодыг уншуулна уу',
      hello: 'Сайн байна уу! Бид Солонгосоос ирсэн баг.', intro: 'Бид та бүхэнтэй хамт дуулж, тоглож, сайхан цагийг өнгөрүүлэхээр ирлээ. Биднийг хүлээн авсанд баярлалаа!' },
    ru: { name: 'Русский', about: 'О нас', msg: 'Наше послание', verse: 'Из Библии', sched: 'Расписание', more: 'Подробнее', contact: 'Контакты', scan: 'Отсканируйте QR-код',
      hello: 'Здравствуйте! Мы команда из Кореи.', intro: 'Мы приехали, чтобы вместе петь, играть и провести с вами время. Спасибо, что приняли нас!' }
  };
  var COLORS = ['#0b6e4f', '#0b3d73', '#b3202a', '#7a4fb0', '#c76a00'];

  function b64u(bytes) {
    var s = '', i, n = 0x8000;
    for (i = 0; i < bytes.length; i += n) s += String.fromCharCode.apply(null, bytes.subarray(i, i + n));
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function unb64u(s) {
    s = s.replace(/-/g, '+').replace(/_/g, '/');
    while (s.length % 4) s += '=';
    var b = atob(s), out = new Uint8Array(b.length);
    for (var i = 0; i < b.length; i++) out[i] = b.charCodeAt(i);
    return out;
  }
  function pipe(bytes, stream) {
    return new Response(new Blob([bytes]).stream().pipeThrough(stream)).arrayBuffer().then(function (a) { return new Uint8Array(a); });
  }
  // 'z' = deflate 압축, 'u' = 압축 안 함 (아주 짧거나 압축을 못 하는 브라우저)
  function pack(obj) {
    var raw = new TextEncoder().encode(JSON.stringify(obj));
    if (!w.CompressionStream) return Promise.resolve('u' + b64u(raw));
    return pipe(raw, new CompressionStream('deflate-raw')).then(function (z) {
      return z.length < raw.length * 0.85 ? 'z' + b64u(z) : 'u' + b64u(raw);
    }, function () { return 'u' + b64u(raw); });
  }
  function unpack(code) {
    try {
      var t = code.charAt(0), b = unb64u(code.slice(1));
      var done = function (bytes) { return JSON.parse(new TextDecoder().decode(bytes)); };
      if (t === 'u') return Promise.resolve(done(b));
      if (t === 'z') {
        if (!w.DecompressionStream) return Promise.reject(new Error('old'));
        return pipe(b, new DecompressionStream('deflate-raw')).then(done);
      }
    } catch (e) { return Promise.reject(e); }
    return Promise.reject(new Error('bad'));
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function safeUrl(u) {
    u = (u || '').trim();
    if (!/^https?:\/\//i.test(u)) u = u ? 'https://' + u : '';
    try { var p = new URL(u); return (p.protocol === 'https:' || p.protocol === 'http:') ? p : null; } catch (e) { return null; }
  }
  function section(root, title, body) {
    var s = el('section', 'mv-sec');
    s.appendChild(el('h2', '', title));
    s.appendChild(body);
    root.appendChild(s);
  }
  function lines(text) {
    var ul = el('ul', 'mv-lines');
    String(text).split('\n').forEach(function (t) { t = t.trim(); if (t) ul.appendChild(el('li', '', t)); });
    return ul;
  }

  // d: {l 언어, h 인사, n 팀 이름, a 소개, m 전하고 싶은 말, v [[출처, 본문]], s 일정, k [[이름, 주소]], c 연락처, x 보안 모드, o 색}
  function render(d, root) {
    var T = L[d.l] || L.en;
    root.innerHTML = '';
    root.setAttribute('lang', d.l || 'en');
    root.style.setProperty('--mv', COLORS[d.o] || COLORS[0]);
    var head = el('header', 'mv-head');
    head.appendChild(el('h1', '', d.h || T.hello));
    if (d.n && !d.x) head.appendChild(el('p', 'mv-team', d.n));
    root.appendChild(head);
    var main = el('div', 'mv-body');
    if (d.a) section(main, T.about, el('p', 'mv-p', d.a));
    if (d.m) section(main, T.msg, el('p', 'mv-p', d.m));
    var vs = (d.v || []).filter(function (v) { return v && (v[0] || v[1]); });
    if (vs.length) {
      var box = el('div', '');
      vs.forEach(function (v) {
        var q = el('blockquote', 'mv-verse');
        if (v[1]) q.appendChild(el('p', '', v[1]));
        if (v[0]) q.appendChild(el('cite', '', v[0]));
        box.appendChild(q);
      });
      section(main, T.verse, box);
    }
    if (d.s) section(main, T.sched, lines(d.s));
    var ks = (d.k || []).map(function (k) { return [k[0], safeUrl(k[1])]; }).filter(function (k) { return k[1]; });
    if (ks.length) {
      var ul = el('ul', 'mv-links');
      ks.forEach(function (k) {
        var li = el('li', ''), a = el('a', '', k[0] || k[1].hostname);
        a.href = k[1].href; a.target = '_blank'; a.rel = 'noopener noreferrer nofollow';
        li.appendChild(a); li.appendChild(el('small', '', k[1].hostname));
        ul.appendChild(li);
      });
      section(main, T.more, ul);
    }
    if (d.c && !d.x) section(main, T.contact, el('p', 'mv-p', d.c));
    root.appendChild(main);
    if (!d.x) {
      var f = el('footer', 'mv-foot');
      var a2 = el('a', '', 'crossero.com');
      a2.href = 'https://crossero.com/mission/'; a2.target = '_blank'; a2.rel = 'noopener';
      f.appendChild(document.createTextNode('Made with '));
      f.appendChild(a2);
      root.appendChild(f);
    }
  }

  w.MS = { L: L, COLORS: COLORS, pack: pack, unpack: unpack, render: render };
})(window);
