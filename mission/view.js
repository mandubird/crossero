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


  // ===== 문장 모음 (mission/phrases.js 의 MP) =====
  // d.p: 고른 문장 id 목록, d.f: 빈칸 값, d.t: 꾸러미 id. 문장 본문은 주소에 넣지 않고 MP에서 꺼낸다.
  var LOC = { th: 'th-TH', mn: 'mn-MN', ja: 'ja-JP', vi: 'vi-VN', id: 'id-ID', en: 'en-US', ko: 'ko-KR' };
  function MPx() { return w.MP || null; }
  function plang(l) { var M = MPx(); if (l === 'ko') return 'ko'; return M && M.langs.indexOf(l) >= 0 ? l : 'en'; }
  function tr(obj, l) { if (!obj) return ''; return obj[l] || obj.en || obj.ko || ''; }
  function fmtDate(s, loc, wd) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(s || '')) return s || '';
    var p = s.split('-'), dt = new Date(+p[0], +p[1] - 1, +p[2], 12), o = { year: 'numeric', month: 'long', day: 'numeric' };
    if (wd) o.weekday = 'long';
    try { return new Intl.DateTimeFormat(loc, o).format(dt); } catch (e) { return s; }
  }
  function fmtTime(s, loc) {
    if (!/^\d{1,2}:\d{2}$/.test(s || '')) return s || '';
    var p = s.split(':'), dt = new Date(2027, 0, 4, +p[0], +p[1]);
    try { return new Intl.DateTimeFormat(loc, { hour: 'numeric', minute: '2-digit' }).format(dt); } catch (e) { return s; }
  }
  function fmtDay(n, loc) { // 0 = 일요일 (2027-01-03은 일요일)
    try { return new Intl.DateTimeFormat(loc, { weekday: 'long' }).format(new Date(2027, 0, 3 + (+n), 12)); } catch (e) { return ''; }
  }
  function slotVals(f, l) {
    f = f || {};
    var loc = LOC[l] || 'en-US', t = f.t1 ? fmtTime(f.t1, loc) + (f.t2 ? ' – ' + fmtTime(f.t2, loc) : '') : '';
    var svc = [];
    if (f.sd !== undefined && f.sd !== '' && f.sd !== null) svc.push(fmtDay(f.sd, loc));
    if (f.st) svc.push(fmtTime(f.st, loc));
    return { date: fmtDate(f.date, loc, true), time: t, place: f.place || '', age: f.age || '', town: f.town || '',
      until: fmtDate(f.until, loc, false), church: f.church || '', svc: svc.join(' '), addr: f.addr || '', phone: f.phone || '' };
  }
  function fill(text, vals) { return String(text).replace(/\{(\w+)\}/g, function (m, k) { return vals[k] || '___'; }); }
  function phraseText(it, l, f) { return fill(l === 'ko' ? it.ko : (it[l] || it.en), slotVals(f, l)); }
  function link(href, label, sub) {
    var li = el('li', ''), a = el('a', '', label);
    a.href = href; a.target = '_blank'; a.rel = 'noopener noreferrer nofollow';
    li.appendChild(a); if (sub) li.appendChild(el('small', '', sub));
    return li;
  }
  function verseRef(v, l) { var M = MPx(); return tr(M.books[v.b], l) + ' ' + v.c + ':' + v.v; }
  function bibleOf(l) { var M = MPx(); return M.bible[l] || M.bible.en; }
  function title(d) {
    var M = MPx(), l = plang(d.l), T = L[d.l] || L.en;
    if (d.h) return d.h;
    if (d.t && M) { for (var i = 0; i < M.packs.length; i++) if (M.packs[i].k === d.t) return tr(M.packs[i].title, l); }
    return T.hello;
  }
  // 고른 문장을 분류 순서대로 그린다. 각 줄 아래에 한국어(.mv-ko, 기본은 숨김)를 붙인다.
  function renderPhrases(d, main) {
    var M = MPx(); if (!M || !d.p || !d.p.length) return;
    var l = plang(d.l), want = {}, f = d.f || {};
    d.p.forEach(function (id) { want[id] = 1; });
    M.cats.forEach(function (cat) {
      var box = el('div', ''), n = 0, links = null;
      function addLink(li) { if (!links) { links = el('ul', 'mv-links'); box.appendChild(links); } links.appendChild(li); }
      if (cat.k === 'word') {
        M.verses.forEach(function (v) {
          if (!want[v.k]) return;
          var b = bibleOf(l), q = el('blockquote', 'mv-verse'), a = el('a', 'mv-read', '📖 ' + tr(M.labels.read, l));
          q.appendChild(el('cite', 'mv-ref', verseRef(v, l)));
          a.href = 'https://www.bible.com/bible/' + b[0] + '/' + v.b + '.' + v.c + '.' + v.v; a.target = '_blank'; a.rel = 'noopener noreferrer nofollow';
          q.appendChild(a);
          if (l !== 'ko') q.appendChild(el('p', 'mv-ko', verseRef(v, 'ko') + ' ' + v.ko));
          else q.appendChild(el('p', '', v.ko));
          box.appendChild(q); n++;
        });
      } else {
        M.items.forEach(function (it) {
          if (it.c !== cat.k || !want[it.k]) return;
          if (it.t === 'map') { var u = safeUrl(f.map); if (u) { addLink(link(u.href, '📍 ' + tr(M.labels.map, l), u.hostname)); n++; } return; }
          if (it.t === 'film') { addLink(link('https://www.jesusfilm.org/watch/jesus.html/' + (M.film[l] || M.film.en) + '.html', '🎬 ' + tr(M.labels.film, l), 'jesusfilm.org')); n++; return; }
          if (it.t === 'bible') { var b = bibleOf(l); addLink(link('https://www.bible.com/bible/' + b[0] + '/JHN.1', '📖 ' + tr(M.labels.bible, l), b[1])); n++; return; }
          links = null;
          var p = el('p', 'mv-ln', phraseText(it, l, f));
          if (l !== 'ko') p.appendChild(el('span', 'mv-ko', phraseText(it, 'ko', f)));
          box.appendChild(p); n++;
        });
      }
      if (n) section(main, tr(cat, l) + (l !== 'ko' ? '' : ''), box);
    });
  }

  // d: {l 언어, h 인사, n 팀 이름, a 소개, m 전하고 싶은 말, v [[출처, 본문]], s 일정, k [[이름, 주소]], c 연락처, x 보안 모드, o 색, p [문장 id], f {빈칸 값}, t 꾸러미 id}
  function render(d, root) {
    var T = L[d.l] || L.en;
    root.innerHTML = '';
    root.setAttribute('lang', d.l || 'en');
    root.style.setProperty('--mv', COLORS[d.o] || COLORS[0]);
    var head = el('header', 'mv-head');
    head.appendChild(el('h1', '', title(d)));
    if (d.n && !d.x) head.appendChild(el('p', 'mv-team', d.n));
    root.appendChild(head);
    var main = el('div', 'mv-body');
    renderPhrases(d, main);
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
    if (d.p && d.p.length && d.l !== 'ko' && !d.x) {
      var kb = el('button', 'mv-kobtn', '한국어 함께 보기');
      kb.type = 'button';
      kb.onclick = function () { var on = root.classList.toggle('mv-showko'); kb.textContent = on ? '한국어 숨기기' : '한국어 함께 보기'; };
      var kw = el('div', 'mv-kow'); kw.appendChild(kb); root.appendChild(kw);
    }
    if (!d.x) {
      var f = el('footer', 'mv-foot');
      var a2 = el('a', '', 'crossero.com');
      a2.href = 'https://crossero.com/mission/'; a2.target = '_blank'; a2.rel = 'noopener';
      f.appendChild(document.createTextNode('Made with '));
      f.appendChild(a2);
      root.appendChild(f);
    }
  }

  w.MS = { L: L, COLORS: COLORS, pack: pack, unpack: unpack, render: render, title: title, phraseText: phraseText, plang: plang, verseRef: verseRef, LOC: LOC };
})(window);
