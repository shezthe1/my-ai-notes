/* 학교생활 한국어 · 클래스 과제 시안 공용 코드
   서버 없이 이 브라우저(localStorage·IndexedDB)에 저장한다. 같은 브라우저의 교사 화면·학생 화면이 기록을 함께 본다.
   - ks.classes        클래스와 구성원
   - ks.hw             보낸 과제
   - ks.sub.{과제}.{번호} 학생 풀이 기록(수업 화면의 과제 모드가 쓴다: lessons/engine.html의 HW)
   - IndexedDB ks-media  녹음·따라 쓰기 그림, 키 "{과제}|{번호}|{문항}"
   실제 서비스에서는 이 함수들을 서버 API로 바꾸면 된다. */
const KS = (() => {
  const get = (k, d) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d } catch (e) { return d } };
  const set = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch (e) { } };
  // 시연용 클래스: 접속번호는 임시(번호 두 자리를 두 번). 구성원 화면에서 바꿀 수 있다.
  const NAMES = ['박효진', '신혜리', '신소영', '조유민', '민윤정', '안가영', '강수지', '김민정', '전예솔', '조다솜', '김윤지', '박지민', '허주환'];
  const DEFAULT = {
    id: 'c1', school: '서울시공초등학교', name: '교육콘텐츠2팀', code: '교콘2팀', teacher: '박효진', created: '26.02.23',
    members: NAMES.map((n, i) => ({ no: i + 1, name: n, sex: i === 12 ? '남' : '여', pin: String(i + 1).padStart(2, '0').repeat(2), multi: false }))
  };
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const pad = n => String(n).padStart(2, '0');
  const fmt = t => { const d = new Date(t); return `${d.getFullYear()}. ${pad(d.getMonth() + 1)}. ${pad(d.getDate())}. ${pad(d.getHours())}:${pad(d.getMinutes())}` };
  const local = t => { const d = new Date(t); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}` };
  const AREA = { L: '듣기', S: '말하기', R: '읽기', W: '쓰기' };
  const LEVELS = [['어려워함', 40, '#e8664a', '#fdeee9'], ['학습필요', 70, '#e5a12c', '#fdf4e2'], ['학습완료', 90, '#3f9e78', '#e8f5ef'], ['잘함', 101, '#3478c4', '#e7f0fa']];
  const K = {
    esc, fmt, local, AREA, LEVELS,
    classes() { let c = get('ks.classes'); if (!c) { c = [DEFAULT]; set('ks.classes', c) } return c },
    cls(id) { return K.classes().find(c => c.id === id) || K.classes()[0] },
    saveClass(c) { set('ks.classes', K.classes().map(x => x.id === c.id ? c : x)) },
    hws(classId) { return get('ks.hw', []).filter(h => !classId || h.classId === classId) },
    hw(id) { return get('ks.hw', []).find(h => h.id === id) },
    addHw(h) { const a = get('ks.hw', []); a.unshift(h); set('ks.hw', a); return h },
    updHw(id, p) { set('ks.hw', get('ks.hw', []).map(h => h.id === id ? Object.assign(h, p) : h)) },
    delHw(id) { set('ks.hw', get('ks.hw', []).filter(h => h.id !== id)); Object.keys(localStorage).filter(k => k.startsWith(`ks.sub.${id}.`)).forEach(k => localStorage.removeItem(k)) },
    newId() { return Math.random().toString(36).slice(2, 7) },
    sub(hwId, no) { return get(`ks.sub.${hwId}.${no}`, null) },
    setSub(hwId, no, s) { set(`ks.sub.${hwId}.${no}`, s) },
    items(file) { return (window.LESSON_ITEMS || {})[file] },
    targets(h) { const c = K.cls(h.classId); return c.members.filter(m => !h.targets || h.targets.includes(m.no)) },
    state(h) { const now = Date.now(); return h.closed || now > h.end ? 'done' : now < h.start ? 'wait' : 'open' },
    dday(h) { const d = Math.ceil((new Date(h.end).setHours(0, 0, 0, 0) - new Date().setHours(0, 0, 0, 0)) / 864e5); return d <= 0 ? '오늘 종료' : `종료 ${d}일 전` },
    /* 학생 한 명의 점수: 정답을 매기는 문항(q·ink)의 첫 시도 정답 수 */
    score(sub, info) {
      const its = info ? info.items : [], sc = its.filter(i => i.kind === 'q' || i.kind === 'ink'), r = (sub && sub.res) || {};
      const ok = sc.filter(i => r[i.id] && r[i.id].ok === true).length;
      return { ok, total: sc.length, pct: sc.length ? Math.round(ok / sc.length * 1000) / 10 : 0, done: its.filter(i => r[i.id] && r[i.id].done).length, all: its.length,
        rec: its.filter(i => i.kind === 'rec' && r[i.id] && r[i.id].rec).length, ink: its.filter(i => i.kind === 'ink' && r[i.id]).length, ms: Object.values(r).reduce((a, x) => a + (x.ms || 0), 0) }
    },
    level(pct) { return LEVELS.findIndex(l => pct < l[1]) },
    media(key) { return new Promise(res => { try { const o = indexedDB.open('ks-media', 1); o.onupgradeneeded = () => o.result.createObjectStore('m'); o.onsuccess = () => { const q = o.result.transaction('m').objectStore('m').get(key); q.onsuccess = () => res(q.result); q.onerror = () => res(null) }; o.onerror = () => res(null) } catch (e) { res(null) } }) },
    donut(pct, col) { return `<div class="donut" style="background:conic-gradient(${col} ${pct * 3.6}deg,#e9e9e9 0)"><span>${pct}<small>%</small></span></div>` },
    qr(text, px = 4) { try { const q = qrcode(0, 'M'); q.addData(unescape(encodeURIComponent(text))); q.make(); return q.createSvgTag(px, 2) } catch (e) { return '' } },
    /* 아이스크림 사이트 공통 머리글(사내 시안용 자리표시) */
    header(on) {
      return `<div class="in"><div class="util"><div><span>아이스크림</span><span>교과서</span><span>AI디지털 교육자료</span><span>연수원</span><span>아이스크림몰</span><span>하이클래스</span><span>띵커벨</span><span>issamGPT</span></div><div class="r"><span>로그아웃</span><a class="${on === 'class' ? 'on' : ''}" href="class.html">우리 반 클래스</a><span>마이페이지</span><span><em>연수혜택</em></span><span>고객센터</span></div></div>
<div class="brand"><a class="logo" href="index.html">i-Scream</a><span class="gsearch">${ICON.search}</span></div>
<nav class="gnb"><span class="ham"><i></i><i></i><i></i></span><span>교과활동</span><span>평가자료</span><span>창의적 체험활동</span><span>쉬는 시간</span><span>자료실</span><span>쌤블로그</span><span>AI평어</span><span>학교자율시간</span><a class="${on === 'gate' ? 'on' : ''}" href="index.html">기초학력관</a></nav></div>`
    },
    footer() { return `<footer class="foot"><div class="in"><span>회사소개</span><span>이용약관</span><b>개인정보 처리방침</b><p>학교생활 한국어 · 클래스 과제 시안 — 기록은 이 브라우저에만 저장됩니다.</p></div></footer>` },
    /* 시연용 예시 기록: 과제 3개와 학생 풀이를 만든다(녹음·그림은 없음) */
    seed(classId) {
      const c = K.cls(classId), L = window.LESSON_ITEMS || {}, day = 864e5, now = Date.now();
      K.hws(c.id).filter(h => h.demo).forEach(h => K.delHw(h.id));
      const pick = [['lessons/g12-L-01.html', -9, -3], ['lessons/g12-R-01.html', -5, -1], ['lessons/g12-W-01.html', -1, 4], ['lessons/g12-S-01.html', 0, 6]];
      let rnd = 7; const r = () => (rnd = (rnd * 9301 + 49297) % 233280) / 233280;
      pick.forEach(([file, s, e], hi) => {
        const info = L[file]; if (!info) return;
        const h = K.addHw({ id: 'demo' + hi, classId: c.id, file, lesson: info.id, title: info.title, unit: info.unit, area: info.area, grade: info.grade, level: info.level, start: now + s * day, end: now + e * day, targets: null, created: now + s * day, demo: true });
        c.members.forEach(m => {
          if (r() < (e < 0 ? .15 : .35)) return;                     // 안 한 학생
          const skill = .35 + ((m.no * 37) % 60) / 100, res = {}; let t = h.start + r() * Math.min(now - h.start, 2 * day);
          info.items.forEach(it => { const ok = it.kind === 'view' || it.kind === 'rec' ? null : r() < skill; const ms = 8000 + r() * 40000; t += ms;
            res[it.id] = { ok, tries: ok === false ? 2 : 1, done: true, ms: Math.round(ms), at: t, rec: it.kind === 'rec' ? true : undefined } });
          const sub = { hw: h.id, st: m.no, lesson: info.id, startedAt: h.start, submittedAt: Math.min(t, now), res, demo: true }; sub.score = K.score(sub, info); K.setSub(h.id, m.no, sub)
        })
      })
    },
    /* ---------- 한국어 초기진단(diag.html) ----------
       과제: { kind:'diag', bank:'g12', areas:['L','S','R','W'], file:'diag.html', ... }
       기록: sub.areas[영역] = { resp:{코드:{ok:true|false|null, v:[고른 것], skip, ms, at}}, done:시각, end:'stop'|'all'|'quit' }
             sub.judge[코드] = 'ok'|'no'  (교사 판정: 녹음·손글씨, 또는 자동 채점 고치기)
       판정: 문항 = 자동 채점(여러 번 묻는 문항은 과반) 또는 교사 판정 → 수준 = 대표 문항 과반 도달
             → 결과 = 1수준부터 이어서 도달한 가장 높은 수준(0이면 '1수준 미도달'). 학생 화면에는 보이지 않는다. */
    DAREA: { L: '듣기', S: '말하기', R: '읽기', W: '쓰기' },
    diagBank(h) { return (window.DIAG || {})[(h && h.bank) || 'g12'] },
    diagRes(sub, area, bank) {
      /* 문항: ok 도달 / no 미도달 / pend 판정 대기(녹음·손글씨) / skip 묻지 않음(앞에서 결정됨) / none 아직
         수준(대표 3문항): 2개 도달 ok, 2개 미도달 no, 판정 대기가 남으면 pend,
         1:1로 갈렸는데 3번째를 묻지 않았으면 check(선생님이 3번째 문항을 직접 확인해 판정) */
      const A = sub && sub.areas && sub.areas[area], its = bank.items[area], J = (sub && sub.judge) || {}, ended = !!(A && A.done);
      const st = {}; its.forEach(it => { const r = A && A.resp[it.c];
        st[it.c] = J[it.c] || (r && r.done ? (r.ok === true ? 'ok' : r.ok === false ? 'no' : 'pend') : ended ? 'skip' : 'none') });
      const lv = [null]; for (let l = 1; l <= 4; l++) { const x = its.filter(i => i.lv === l), n = x.length, need = Math.floor(n / 2) + 1, c = k => x.filter(i => st[i.c] === k).length;
        const ok = c('ok'), no = c('no'), pend = c('pend');
        lv.push({ n, ok, no, pend, s: ok >= need ? 'ok' : no > n - need ? 'no' : pend ? 'pend' : ok + no === 0 ? (ended ? 'no' : 'none') : ended ? 'check' : 'none' }) }
      let level = 0; while (level < 4 && lv[level + 1].s === 'ok') level++;
      const next = level < 4 ? lv[level + 1].s : 'ok';
      return { st, lv, level, wait: next === 'pend' || next === 'check' || (next === 'none' && !ended && !!A), pend: Object.values(st).filter(v => v === 'pend').length + lv.filter(x => x && x.s === 'check').length, started: !!A, done: ended }
    },
    putMedia(key, val) { return new Promise(res => { try { const o = indexedDB.open('ks-media', 1); o.onupgradeneeded = () => o.result.createObjectStore('m'); o.onsuccess = () => { const t = o.result.transaction('m', 'readwrite'); t.objectStore('m').put(val, key); t.oncomplete = () => res(true); t.onerror = () => res(false) }; o.onerror = () => res(false) } catch (e) { res(false) } }) },
    clearAll() { set('ks.hw', []); Object.keys(localStorage).filter(k => k.startsWith('ks.sub.')).forEach(k => localStorage.removeItem(k)); try { indexedDB.deleteDatabase('ks-media') } catch (e) { } }
  };
  return K
})();
const ICON = {
  search: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>',
  qr: '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM20 14v1M14 20h1M18 18h3v3"/></svg>',
  user: '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#aaa" stroke-width="1.8"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>',
  people: '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><circle cx="9" cy="8" r="3.5"/><circle cx="17" cy="9" r="2.5"/><path d="M2 20c.8-3.8 3.6-6 7-6s6.2 2.2 7 6zM15 14.4c2.8.1 5.2 2 6 5.6h-4.3c-.3-2.2-.9-4-1.7-5.6z"/></svg>',
  doc: '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M6 2h8l5 5v15H6z" opacity=".25"/><path d="M14 2v5h5M9 13h6M9 17h6" stroke="currentColor" stroke-width="1.8" fill="none"/></svg>'
};
