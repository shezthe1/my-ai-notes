/* lessons/out/의 완성 차시를 gate/lessons/에 영문 이름으로 복사하고,
   클래스 과제 화면이 쓰는 문항 목록(items.js: LESSON_ITEMS)을 만든다.
   문항 목록은 수업 화면 과제 모드(engine.html의 HW.items)에서 그대로 읽어 온다.
   실행: node gate/make_items.js */
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const OUT = path.join(__dirname, '../lessons/out'), DST = path.join(__dirname, 'lessons');
const G = { '초1~2': 'g12', '초3~4': 'g34', '초5~6': 'g56' }, A = { '듣기': 'L', '말하기': 'S', '읽기': 'R', '쓰기': 'W' };
(async () => {
  const b = await chromium.launch(), p = await b.newPage(), res = {};
  for (const f of fs.readdirSync(OUT).filter(f => f.endsWith('.html')).sort()) {
    const m = f.match(/^(초\d~\d)-(듣기|말하기|읽기|쓰기)-(\d+)\.html$/); if (!m) continue;
    const name = `${G[m[1]]}-${A[m[2]]}-${m[3]}.html`;
    fs.copyFileSync(path.join(OUT, f), path.join(DST, name));
    await p.goto('file://' + path.join(DST, name) + '?hw=_&st=0');
    res['lessons/' + name] = await p.evaluate(() => ({ id: L.meta.id, title: L.title, unit: L.unit || '', grade: L.meta.grade, area: L.meta.area, level: L.meta.level,
      acts: L.acts.map(a => a.title), items: HW.items }));
    await p.evaluate(() => localStorage.clear());
    console.log(name, res['lessons/' + name].items.length);
  }
  fs.writeFileSync(path.join(__dirname, 'items.js'), '/* make_items.js가 만든 파일. 직접 고치지 않는다. */\nwindow.LESSON_ITEMS=' + JSON.stringify(res) + ';\n');
  await b.close();
})();
