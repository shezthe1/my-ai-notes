// tools/objects.html의 SVG 사물을 2배 해상도 투명 PNG로 렌더: node tools/render_objects.js tools/objects.html <출력 폴더>
const {chromium}=require('playwright');
const IDS=['book','ruler','paper','scissors','glue','eraser','pencil','textbook','colored_paper'];
(async()=>{const [,,html,out]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:800,height:600},deviceScaleFactor:2});
await p.goto('file://'+require('path').resolve(html));await p.evaluate(()=>document.fonts.ready);
for(const id of IDS){const el=await p.$('#'+id);await el.screenshot({path:`${out}/${id}_raw.png`,omitBackground:true});}
await b.close();})();
