/* 부활절 어린양 스티커팩 — 코드로 파일 풀기 (브라우저 안에서만, 서버로 코드를 보내지 않음)
 * f/keys.json: 살아 있는 코드마다 파일 키(K)를 그 코드로 잠근 것들. 맞는 코드만 K를 꺼낼 수 있다.
 * f/*.bin: K로 암호화된 PDF·zip. 코드 없이 받으면 쓸 수 없는 데이터.
 * 만드는 쪽: 비공개 mandu-plans tools/easter-pack/make_pack.py (norm 규칙이 같아야 함). */
(function (root) {
  var ALPHA = '23456789ABCDEFGHJKMNPQRSTUVWXYZ';
  function norm(code) {
    var s = String(code || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
    if (s.indexOf('CRSE1') !== 0) return null;
    s = s.slice(5);
    if (s.length !== 12) return null;
    for (var i = 0; i < s.length; i++) if (ALPHA.indexOf(s[i]) < 0) return null;
    return s;
  }
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  // code → 파일 키(CryptoKey) 또는 null
  async function unlock(code, keysJson, subtle) {
    subtle = subtle || crypto.subtle;
    var n = norm(code);
    if (!n) return { ok: false, why: 'format' };
    var base = await subtle.importKey('raw', new TextEncoder().encode(n), 'PBKDF2', false, ['deriveKey']);
    var wk = await subtle.deriveKey({ name: 'PBKDF2', salt: b64(keysJson.salt), iterations: keysJson.iter, hash: 'SHA-256' },
      base, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    for (var i = 0; i < keysJson.keys.length; i++) {
      var w = b64(keysJson.keys[i]);
      try {
        var raw = await subtle.decrypt({ name: 'AES-GCM', iv: w.slice(0, 12) }, wk, w.slice(12));
        var k = await subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']);
        return { ok: true, key: k };
      } catch (e) { /* 이 칸은 다른 코드 것 */ }
    }
    return { ok: false, why: 'wrong' };
  }
  async function openFile(buf, key, subtle) {
    subtle = subtle || crypto.subtle;
    var u = new Uint8Array(buf);
    return subtle.decrypt({ name: 'AES-GCM', iv: u.slice(0, 12) }, key, u.slice(12));
  }
  var api = { norm: norm, unlock: unlock, openFile: openFile };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.EasterPack = api;
})(typeof window !== 'undefined' ? window : globalThis);
