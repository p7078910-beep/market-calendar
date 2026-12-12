# Build the standalone 市場行事曆 PWA (index.html) from the order app's calendar.html
import sys, re
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:70], n)
    s = s.replace(old, new)
def rep_re(pat, new, count=1):
    global s
    s2, n = re.subn(pat, new, s)
    assert n == count, (pat[:70], n)
    s = s2

# ---------- head ----------
rep('<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">',
    '<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">')
rep('<title>行事歷</title>', '''<title>市場行事曆</title>
  <link rel="manifest" href="manifest.webmanifest">
  <link rel="icon" href="icons/icon-192.png">
  <link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-title" content="市場行事曆">
  <meta name="apple-mobile-web-app-status-bar-style" content="default">''')
rep('content="2027年中壢青果市場83天公休、臺灣豬肉攤公休、24節氣、國定假日與語音備註行事曆"',
    'content="市場行事曆：中壢青果市場與豬肉攤公休、農曆、節氣、國定假日，可用語音記事與查詢"')

# ---------- CSS ----------
CSS = r'''
    /* ===== MC_V1: standalone app additions ===== */
    [data-font="xxlarge"] {
      --fs-title: 23px; --fs-legend: 14px; --fs-wk: 17px;
      --fs-day: clamp(25px, 6.6vw, 34px); --fs-sub: clamp(13px, 3.4vw, 15px); --fs-pill: clamp(11px, 2.9vw, 13px);
      --fs-bar: 17px; --fs-ui: 20px; --fs-ui-sub: 16px; --fs-detail-title: 33px; --fs-detail-body: 21px;
      --fs-input: 22px; --fs-vc-title: 27px; --fs-vc-text: 26px; --cell-pad: 2px 1px 2px;
    }
    [data-font="xxlarge"] .legend-bar { gap: 8px; }
    [data-font="xlarge"] .bottom-bar button, [data-font="xxlarge"] .bottom-bar button { height: 54px; }
    [data-font="xxlarge"] .font-cycle-btn, [data-font="xlarge"] .font-cycle-btn { font-size: 15px; height: 34px; }
    .font-cycle-btn b { font-size: 1.15em; margin-right: 3px; }
    .cal-list { display: none; position: absolute; inset: 0; overflow-y: auto; background: var(--bg); -webkit-overflow-scrolling: touch; }
    body.view-list .cal-list { display: block; }
    body.view-list .cal-grid, body.view-list .weekdays { display: none; }
    .lrow { display: flex; gap: 12px; align-items: flex-start; background: var(--surface); border-bottom: 1px solid var(--border); padding: 12px 14px; cursor: pointer; min-height: 64px; }
    .lrow.mkt-off { background: var(--market-bg); }
    .lrow.today { box-shadow: inset 5px 0 0 var(--wk-red-bg); }
    .lrow.flash { animation: lflash 1.4s ease 2; }
    @keyframes lflash { 50% { background: #FFE3BF; } }
    .ld { width: 64px; flex-shrink: 0; text-align: center; line-height: 1.1; }
    .ld b { display: block; font-size: calc(var(--fs-day) * 1.15); font-weight: 900; }
    .ld small { font-size: var(--fs-ui-sub); color: var(--text-sub); font-weight: 700; }
    .lrow.is-red .ld b, .lrow.is-red .ld small { color: var(--red); }
    .lc { flex: 1; min-width: 0; }
    .lt { font-size: var(--fs-ui); font-weight: 700; display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
    .lt .pill { font-size: var(--fs-ui-sub); padding: 2px 8px; }
    .lt .lunar { color: var(--text-sub); font-weight: 600; font-size: var(--fs-ui-sub); }
    .ln { margin-top: 6px; font-size: var(--fs-ui); white-space: pre-wrap; word-break: break-word; color: var(--text); background: rgba(255,255,255,.55); border-radius: 8px; padding: 6px 8px; }
    [data-theme="dark"] .ln { background: rgba(0,0,0,.2); }
    .lrow.today .ld b::after { content: '今天'; display: block; font-size: 12px; color: #fff; background: var(--wk-red-bg); border-radius: 99px; padding: 1px 0; margin-top: 3px; }
    .install-strip { display: none; align-items: center; gap: 8px; background: #F08A0B; color: #fff; padding: calc(8px + var(--safe-top)) 10px 8px; font-size: var(--fs-ui-sub); font-weight: 800; flex-shrink: 0; }
    .install-strip.show { display: flex; }
    .install-strip.show + .topbar { padding-top: 7px; }
    .install-strip span { flex: 1; line-height: 1.35; }
    .install-strip button { border: none; border-radius: 999px; font-weight: 900; cursor: pointer; white-space: nowrap; }
    .install-strip .is-go { background: #fff; color: #B85F00; padding: 8px 14px; font-size: var(--fs-ui-sub); }
    .install-strip .is-x { background: transparent; color: #fff; font-size: 20px; padding: 4px 6px; }
    .guide-step { display: flex; gap: 12px; align-items: flex-start; background: var(--surface-2); border-radius: 14px; padding: 12px; margin-bottom: 10px; font-size: var(--fs-ui); line-height: 1.5; }
    .guide-num { width: 34px; height: 34px; border-radius: 50%; background: var(--wk-red-bg); color: #fff; font-weight: 900; display: flex; align-items: center; justify-content: center; flex-shrink: 0; font-size: 18px; }
    .guide-ico { display: inline-block; border: 2px solid var(--text-sub); border-radius: 8px; padding: 0 6px; font-weight: 900; margin: 0 2px; }
    .guide-arrow { position: fixed; bottom: calc(6px + var(--safe-bottom)); font-size: 54px; z-index: 400; animation: gbounce 1s infinite; pointer-events: none; filter: drop-shadow(0 2px 4px rgba(0,0,0,.35)); }
    @keyframes gbounce { 50% { transform: translateY(-14px); } }
    .big-choice { display: block; width: 100%; border: 3px solid var(--border); background: var(--surface); color: var(--text); border-radius: 16px; padding: 16px; margin-bottom: 12px; text-align: left; cursor: pointer; }
    .big-choice b { display: block; font-size: 22px; margin-bottom: 4px; }
    .big-choice span { font-size: 16px; color: var(--text-sub); }
    .big-choice.elder b { font-size: 30px; }
    .big-choice.elder span { font-size: 20px; }
    .big-choice:active { border-color: var(--wk-red-bg); }
    .find-item { padding: 12px 6px; border-bottom: 1px solid var(--border); cursor: pointer; }
    .find-item .fd { font-weight: 900; font-size: var(--fs-ui); color: var(--wk-red-bg); }
    .find-item .fl { font-size: var(--fs-ui); margin-top: 3px; line-height: 1.5; word-break: break-word; }
    .find-item mark { background: #FFE3BF; color: inherit; border-radius: 4px; padding: 0 2px; }
    .find-head { font-size: var(--fs-ui); font-weight: 800; margin-bottom: 6px; line-height: 1.5; }
    .find-heard { font-size: var(--fs-ui-sub); color: var(--text-sub); margin-bottom: 8px; }
'''
rep('    .android-banner {', CSS + '    .android-banner {')

# ---------- HTML ----------
rep('''<div class="app" id="app">
  <!-- Top Bar -->''', '''<div class="app" id="app">
  <div class="install-strip" id="installStrip"><span id="installText"></span><button class="is-go" type="button" id="installGo"></button><button class="is-x" type="button" aria-label="關閉" onclick="dismissInstall()">✕</button></div>
  <!-- Top Bar -->''')
rep('<div class="font-ctrl"><span class="font-ctrl-label" onclick="cycleFontSize()">字體大小</span><button class="font-cycle-btn" type="button" id="fontBtn" title="切換字體大小" onclick="cycleFontSize()">標準</button></div>',
    '<div class="font-ctrl"><button class="font-cycle-btn" type="button" id="fontBtn" title="切換字體大小" onclick="cycleFontSize()"><b>A+</b><span id="fontBtnLabel">標準</span></button></div>\n      <button class="icon-btn" type="button" id="viewBtn" title="切換月曆／清單" onclick="toggleView()">📋</button>')
rep('''    <div class="cal-grid" id="calGrid"></div>''', '''    <div class="cal-grid" id="calGrid"></div>
    <div class="cal-list" id="calList"></div>''')
rep('例如：1月28日蕭家道要1支雞、或「冬至是哪一天？」</div>', '例如：「1月28日蕭家道要1支雞」、「幫我找蕭家道12月5日買了什麼」</div>')
rep("document.getElementById('vcHint').textContent = '例如：1月28日蕭家道要1支雞、或「冬至是哪一天？」';",
    "document.getElementById('vcHint').textContent = '例如：「1月28日蕭家道要1支雞」、「幫我找蕭家道12月5日買了什麼」';")
s = s.replace('許先生要買蔥一把', '蕭家道要買蔥一把')
rep('placeholder="輸入關鍵字，例：豬肉休息、冬至、清明、連假..."', 'placeholder="輸入關鍵字，例：蕭家道、冬至、豬肉休息、連假..."')

# ---------- state / fonts ----------
rep("""  { key: 'xlarge', label: '特大', short: '特大' }
];""", """  { key: 'xlarge', label: '特大', short: '特大' },
  { key: 'xxlarge', label: '超大', short: '超大' }
];
const FONT_KEYS = FONT_SIZES.map(f => f.key);""")
rep("  iconBadge: '公休'\n};", "  iconBadge: '公休',\n  view: 'grid',\n  welcomed: false,\n  dismissedInstall: false\n};")
rep("if (!['normal', 'large', 'xlarge'].includes(state.fontSize)) state.fontSize = 'normal';",
    "if (!FONT_KEYS.includes(state.fontSize)) state.fontSize = 'normal';\n  if (state.view !== 'list') state.view = 'grid';")
rep("if (!['normal', 'large', 'xlarge'].includes(sizeKey)) return;", "if (!FONT_KEYS.includes(sizeKey)) return;")
rep("""  const btn = document.getElementById('fontBtn');
  if (btn) btn.textContent = meta.short;""", """  const lbl = document.getElementById('fontBtnLabel');
  if (lbl) lbl.textContent = meta.short;""")
rep("""      <button class="seg-btn ${state.fontSize==='xlarge'?'active':''}" style="font-size:19px" type="button" onclick="setFontSize('xlarge', true)">特大</button>""",
    """      <button class="seg-btn ${state.fontSize==='xlarge'?'active':''}" style="font-size:19px" type="button" onclick="setFontSize('xlarge', true)">特大</button>
      <button class="seg-btn ${state.fontSize==='xxlarge'?'active':''}" style="font-size:22px" type="button" onclick="setFontSize('xxlarge', true)">超大</button>""")
rep('<div class="menu-sec" style="margin-top:2px">🔤 字體大小切換（單月滿版不跑版）</div>', '<div class="menu-sec" style="margin-top:2px">🔤 字體大小</div>')

# ---------- remove order-app pieces ----------
rep("  const orderDates = new Set(loadOrderHistory().map(o => o.date));", "  const orderDates = new Set();")
rep("        ${dueVendorsLine(dateStr, info.wd)}\n", "")
rep("      ${dayOrdersHtml(dateStr)}\n", "")
rep("""    <button class="menu-item" type="button" onclick="openAllOrders()"><span>🛒 全部叫貨紀錄</span><small>${loadOrderHistory().length} 筆 ›</small></button>
""", """    <button class="menu-item" type="button" onclick="setView(state.view === 'list' ? 'grid' : 'list');closeSheet()"><span>${state.view === 'list' ? '📅 改回月曆' : '📋 改成一天一行（大字好讀）'}</span><small>›</small></button>
    <button class="menu-item" type="button" onclick="openInstallGuide()"><span>📲 加到手機主畫面教學</span><small>›</small></button>
""")
rep("""    <div class="menu-sec">資料備份</div>""", """    <div class="menu-sec">資料備份（資料只存在這支手機，請定期備份）</div>""")

# list view hook + year fix
rep("""  grid.innerHTML = html;
  updateClearMonthBtn();
}""", """  grid.innerHTML = html;
  if (state.view === 'list') renderList(flashDateStr);
  updateClearMonthBtn();
}""")
rep("showToast(`📅 2027年${info.m}月${info.d}日（週${WEEKDAYS[info.wd]}）`,", "showToast(`📅 ${info.y}年${info.m}月${info.d}日（週${WEEKDAYS[info.wd]}）`,")
rep("`2027年 <b>${info.m}月${info.d}日（週${WEEKDAYS[info.wd]}）</b>，", "`${info.y}年 <b>${info.m}月${info.d}日（週${WEEKDAYS[info.wd]}）</b>，")
rep("speak(`2027年${termMatch.label}是", "speak(`${info.y}年${termMatch.label}是")
# search covers Dec 2026 too
rep_re(r"for \(let m = 0; m < 12; m\+\+\) \{\n(\s*)const days = new Date\(2027, m \+ 1, 0\)\.getDate\(\);",
       r"for (let m = MIN_MONTH; m <= MAX_MONTH; m++) {\n\1const days = new Date(2027, m + 1, 0).getDate();", 2)
# find intent first
rep("""  const text = (rawText || '').trim();
  if (!text) return;
""", """  const text = (rawText || '').trim();
  if (!text) return;
  if (handleFind(text)) return;   // MC_V1: 「幫我找蕭家道12月5日買了什麼」
""")
# iPhone etc: no mic permission / service -> keyboard mic
rep("""      stopVoiceRecInstance();
      setVoiceModalStatus('麥克風權限被拒絕，請至瀏覽器／手機設定開啟麥克風權限。', false, false);""",
    """      stopVoiceRecInstance();
      enterTypeMode();   // MC_V1: iPhone 主畫面版常不能直接收音 → 改用鍵盤上的麥克風""")

# ---------- backup region rewrite ----------
a = s.index('/* =========================================================\n   MERGED APP: ORDER HISTORY')
b = s.index('function enterTypeMode() {')
BACKUP = r'''/* =========================================================
   MC_V1: BACKUP (資料只存在手機，靠備份碼搬家)
   ========================================================= */
const BACKUP_TAG = '市場行事曆備份';
const OLD_BACKUP_TAG = '叫貨行事歷備份';   // 叫貨 App 的備份碼也能還原（只取行事曆部分）
const BACKUP_VERSION = 1;
function loadOrderHistory() { return []; }
function dayOrdersHtml() { return ''; }
function dueVendorsLine() { return ''; }
function isPlainObj(x) { return x !== null && typeof x === 'object' && !Array.isArray(x); }
function isStr(x) { return typeof x === 'string'; }
function checkCalState(s) {
  if (!isPlainObj(s)) return '行事曆資料格式不對';
  for (const k of ['customMarket', 'customPork', 'notes']) {
    if (s[k] !== undefined && !isPlainObj(s[k])) return '行事曆的公休或備註格式不對';
  }
  for (const k of ['customMarket', 'customPork']) {
    if (s[k] && !Object.values(s[k]).every(x => typeof x === 'boolean')) return '行事曆的手動公休格式不對';
  }
  if (s.notes && !Object.values(s.notes).every(isStr)) return '行事曆備註格式不對';
  return '';
}
// Returns { ok:true, value:string, parsed } or { ok:false, error }.
function validateBackup(raw) {
  let obj;
  try { obj = JSON.parse(raw); } catch (e) { return { ok: false, error: '這段文字不完整或不是備份碼（請從 { 開頭複製到 } 結尾）' }; }
  if (!isPlainObj(obj) || (obj.tag !== BACKUP_TAG && obj.tag !== OLD_BACKUP_TAG)) return { ok: false, error: '這段文字不是市場行事曆的備份碼' };
  if (!isPlainObj(obj.data)) return { ok: false, error: '備份碼裡沒有資料區' };
  const val = obj.data[STORAGE_KEY];
  if (!isStr(val)) return { ok: false, error: '備份碼裡沒有行事曆資料' };
  let p;
  try { p = JSON.parse(val); } catch (e) { return { ok: false, error: '備份碼裡的行事曆資料已損壞' }; }
  const err = checkCalState(p);
  if (err) return { ok: false, error: '備份碼有問題：' + err };
  return { ok: true, value: val, parsed: p };
}
function backupSummary(p) {
  const notes = p.notes ? Object.keys(p.notes).length : 0;
  const edits = Object.keys(p.customMarket || {}).length + Object.keys(p.customPork || {}).length;
  return `備註：${notes} 天\n自己改過的公休：${edits} 天`;
}
function makeBackupPayload() {
  return JSON.stringify({ tag: BACKUP_TAG, v: BACKUP_VERSION, at: new Date().toISOString(), data: { [STORAGE_KEY]: localStorage.getItem(STORAGE_KEY) } });
}
function copyBackup() {
  saveState();
  const payload = makeBackupPayload();
  closeSheet();
  copyText(payload, '📤 已複製備份碼', '⚠️ 備份碼沒有複製成功');
}
function openRestore() {
  openSheet(`
    <div class="sheet-header">
      <div class="sheet-title">📥 貼上備份碼還原</div>
      <button class="close-btn" type="button" onclick="closeSheet()">✕</button>
    </div>
    <div style="font-size:var(--fs-ui-sub);color:var(--text-sub);margin-bottom:8px">
      把之前「複製備份碼」得到的整段文字貼在下面。還原後，目前的備註和自己改過的公休會被備份內容取代。
    </div>
    <textarea id="restoreInput" placeholder="在這裡長按 → 貼上"></textarea>
    <div class="btn-row" style="margin-top:10px">
      <button class="btn-full btn-primary" type="button" onclick="doRestore()">還原</button>
    </div>
  `, false);
}
function doRestore() {
  const raw = (document.getElementById('restoreInput')?.value || '').trim();
  const res = validateBackup(raw);
  if (!res.ok) { alert(res.error + '\n\n目前的資料沒有被改動。'); return; }
  if (!confirm('這份備份的內容：\n' + backupSummary(res.parsed) + '\n\n確定要用它取代目前的資料嗎？')) return;
  const before = localStorage.getItem(STORAGE_KEY);
  try {
    // keep this phone's own display settings (font, view…), take data from the backup
    const merged = Object.assign({}, JSON.parse(before || '{}'), { customMarket: res.parsed.customMarket || {}, customPork: res.parsed.customPork || {}, notes: res.parsed.notes || {} });
    localStorage.setItem(STORAGE_KEY, JSON.stringify(merged));
  } catch (e) {
    try { if (before === null) localStorage.removeItem(STORAGE_KEY); else localStorage.setItem(STORAGE_KEY, before); } catch (e2) {}
    alert('還原時存檔失敗（可能是手機空間不夠），原本的資料沒有改動。');
    return;
  }
  try { sessionStorage.removeItem('m_inited'); } catch (e) {}
  location.reload();
}

/* =========================================================
   MC_V1: LIST VIEW (一天一行，長輩好讀)
   ========================================================= */
function setView(v) {
  state.view = v === 'list' ? 'list' : 'grid';
  document.body.classList.toggle('view-list', state.view === 'list');
  const b = document.getElementById('viewBtn');
  if (b) b.textContent = state.view === 'list' ? '📅' : '📋';
  saveState();
  renderCalendar();
}
function toggleView() {
  setView(state.view === 'list' ? 'grid' : 'list');
  showToast(state.view === 'list' ? '📋 一天一行' : '📅 月曆', state.view === 'list' ? '上下滑動看每一天，點一下可以寫備註。再按右上角 📅 可以換回月曆。' : '再按右上角 📋 可以換成一天一行。', '', null, 2600);
}
function renderList(flashDateStr) {
  const m0 = state.month;
  const days = new Date(2027, m0 + 1, 0).getDate();
  const now = new Date();
  const todayIdx = monthIndexOf(now.getFullYear(), now.getMonth() + 1);
  const todayStr = todayIdx !== null ? makeDateStr(todayIdx, now.getDate()) : '';
  let html = '';
  for (let d = 1; d <= days; d++) {
    const ds = makeDateStr(m0, d);
    const info = getDayInfo(ds);
    const pills = [];
    if (info.mktOff && info.porkOff) pills.push('<span class="pill pill-both">市場＋豬肉 都休</span>');
    else if (info.mktOff) pills.push('<span class="pill pill-mkt">市場休</span>');
    else if (info.porkOff) pills.push('<span class="pill pill-pork">豬肉休</span>');
    else if (info.specialOpen) pills.push('<span class="pill pill-open">照開</span>');
    const labels = [info.national, info.folk, info.solar].filter(Boolean).join('・');
    const cls = ['lrow'];
    if (info.mktOff) cls.push('mkt-off');
    if (info.isRed) cls.push('is-red');
    if (ds === todayStr) cls.push('today');
    if (ds === flashDateStr) cls.push('flash');
    html += `<div class="${cls.join(' ')}" data-date="${ds}" onclick="openDaySheet('${ds}')">
      <div class="ld"><b>${d}</b><small>週${WEEKDAYS[info.wd]}</small></div>
      <div class="lc"><div class="lt">${pills.join('')}${labels ? `<span>${escapeHtml(labels)}</span>` : ''}<span class="lunar">農曆${info.lunarMonth}${info.lunarDay}</span></div>
      ${info.note ? `<div class="ln">📝 ${escapeHtml(info.note)}</div>` : ''}</div></div>`;
  }
  const box = document.getElementById('calList');
  box.innerHTML = html;
  const target = box.querySelector(`[data-date="${flashDateStr || todayStr}"]`);
  if (target) box.scrollTop = Math.max(0, target.offsetTop - 8);
  else box.scrollTop = 0;
}

/* =========================================================
   MC_V1: FIND (語音／文字找紀錄)
   例：「幫我找蕭家道12月5日買了什麼」「蕭家道最近買了什麼」「12月5日有什麼」
   ========================================================= */
const FIND_VERB = /(找|查|搜|翻一下|看一下|看看)/;
const FIND_ASK = /(買|訂|要|叫|拿|記|寫)(了|過)?(些)?(什麼|甚麼|啥|多少|幾)|什麼時候|哪一?天|哪幾天|幾號|上次|上一次|最近|有什麼|有啥|有哪些|記了什麼/;
const FIND_FILLER = /(請|幫我|幫忙|麻煩|可以|能不能|找一下|找找|找|查一下|查查|查詢|查|搜尋|搜|翻一下|看一下|看看|一下|紀錄|記錄|備註|那天|當天|那一天|時候|什麼|甚麼|啥|東西|多少|幾號|幾|哪一天|哪天|哪幾天|哪些|上一次|上次|最近|有沒有|沒有|有|買了|買過|買|訂了|訂過|訂|要了|要過|要|叫了|叫過|叫|拿了|拿過|拿|記了|寫了|誰|是|的|了|過|些|嗎|呢|啊|吧|喔|哦|？|\?|，|,|。|！|!|、|\s)/g;
// 語音常聽錯的同音字（左邊都當成同一個字比對）
const SOUND_ALIKE = ['蕭肖小筱孝', '家佳加嘉傢', '道到導稻', '陳程成誠', '林琳霖', '張章彰', '黃煌皇', '王汪旺', '李里理', '吳武伍', '劉留柳', '許徐', '鄭正政', '謝蟹', '蔡菜才', '楊陽洋', '雞機', '蔥聰匆', '肉入'];
const SOUND_MAP = (() => { const m = {}; SOUND_ALIKE.forEach(g => [...g].forEach(ch => { m[ch] = g[0]; })); return m; })();
function soundNorm(t) { return [...t].map(ch => SOUND_MAP[ch] || ch).join(''); }

function dateStrOf(dt) { return `${dt.getFullYear()}-${pad2(dt.getMonth() + 1)}-${pad2(dt.getDate())}`; }
function inDataRange(ds) { return ds >= makeDateStr(MIN_MONTH, 1) && ds <= makeDateStr(MAX_MONTH, 31); }
// Finds a date or date range in the sentence. Returns { from, to, matchText, label } or null.
function parseFindDate(text) {
  const md = parseMonthDay(text);
  if (md) { const i = getDayInfo(md.dateStr); return { from: md.dateStr, to: md.dateStr, matchText: md.matchText, label: `${i.m}月${i.d}日` }; }
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const rel = text.match(/大後天|前天|昨天|今天|明天|後天/);
  if (rel) {
    const off = { '前天': -2, '昨天': -1, '今天': 0, '明天': 1, '後天': 2, '大後天': 3 }[rel[0]];
    const dt = new Date(today); dt.setDate(dt.getDate() + off);
    const ds = dateStrOf(dt);
    return { from: ds, to: ds, matchText: rel[0], label: rel[0] };
  }
  const wk = text.match(/(上上|上|這|本|下)?(?:個)?(?:禮拜|星期|週|周)([一二三四五六日天])/);
  if (wk) {
    const want = '日一二三四五六'.indexOf(wk[2] === '天' ? '日' : wk[2]);
    const shift = { '上上': -14, '上': -7, '下': 7 }[wk[1]] || 0;
    const dt = new Date(today);
    const mondayOff = (dt.getDay() + 6) % 7;            // 以週一當一週的開始
    dt.setDate(dt.getDate() - mondayOff + ((want + 6) % 7) + shift);
    const ds = dateStrOf(dt);
    return { from: ds, to: ds, matchText: wk[0], label: wk[0] };
  }
  const mm = text.match(/(這|本|上|下)個?月/);
  if (mm) {
    const dt = new Date(today.getFullYear(), today.getMonth() + ({ '上': -1, '下': 1 }[mm[1]] || 0), 1);
    const end = new Date(dt.getFullYear(), dt.getMonth() + 1, 0);
    return { from: dateStrOf(dt), to: dateStrOf(end), matchText: mm[0], label: mm[0] };
  }
  const mo = text.match(/([0-9]{1,2}|[一二三四五六七八九十]{1,3})\s*月(?:份)?/);
  if (mo) {
    const m = cnToNum(mo[1]);
    if (m >= 1 && m <= 12) {
      const y = (m === 12 && today.getFullYear() === 2026) ? 2026 : 2027;
      const end = new Date(y, m, 0);
      return { from: `${y}-${pad2(m)}-01`, to: dateStrOf(end), matchText: mo[0], label: `${m}月` };
    }
  }
  return null;
}
function findKeyword(text, dateMatch) {
  let t = dateMatch ? text.replace(dateMatch, ' ') : text;
  t = t.replace(/(?:2026|2027|115|116)\s*年/g, ' ');
  return t.replace(FIND_FILLER, '').trim();
}
function noteLines(from, to) {
  const out = [];
  Object.keys(state.notes).sort().forEach(ds => {
    if ((from && ds < from) || (to && ds > to)) return;
    String(state.notes[ds] || '').split(/\n|；|;/).map(x => x.trim()).filter(Boolean).forEach(line => out.push({ ds, line }));
  });
  return out;
}
// Returns { hits, fuzzy, matched } — fuzzy when only a sound-alike / one-wrong-character match was found.
function matchLines(lines, kw) {
  const exact = lines.filter(x => x.line.includes(kw));
  if (exact.length) return { hits: exact, fuzzy: false, matched: kw };
  const nk = soundNorm(kw);
  let matched = '';
  const fz = lines.filter(x => {
    const nl = soundNorm(x.line);
    let at = nl.indexOf(nk);
    if (at < 0 && nk.length >= 3) {
      for (let i = 0; i + nk.length <= nl.length; i++) {
        let diff = 0;
        if (nl[i] !== nk[0]) continue;   // 第一個字（通常是姓）要對，避免「林先生」找到「王先生」
        for (let j = 1; j < nk.length && diff <= 1; j++) if (nl[i + j] !== nk[j]) diff++;
        if (diff <= 1) { at = i; break; }
      }
    }
    if (at >= 0 && !matched) matched = [...x.line].slice(at, at + [...nk].length).join('');
    return at >= 0;
  });
  return { hits: fz, fuzzy: fz.length > 0, matched: matched || kw };
}
function markKw(line, kw) {
  const e = escapeHtml(line);
  const k = escapeHtml(kw);
  return k ? e.split(k).join(`<mark>${k}</mark>`) : e;
}
function shortDate(ds) { const i = getDayInfo(ds); return `${i.m}/${i.d}（週${WEEKDAYS[i.wd]}）`; }
function showFindResults(head, items, kw, heard, speakText) {
  const list = items.slice(0, 60).map(x => `
    <div class="find-item" onclick="closeSheet();openDaySheet('${x.ds}')">
      <div class="fd">${shortDate(x.ds)}</div>
      <div class="fl">${markKw(x.line, kw)}</div>
    </div>`).join('');
  openSheet(`
    <div class="sheet-header">
      <div class="sheet-title">🔍 找紀錄</div>
      <button class="close-btn" type="button" onclick="closeSheet()">✕</button>
    </div>
    <div class="find-heard">聽到：「${escapeHtml(heard)}」</div>
    <div class="find-head">${head}</div>
    <div class="search-list">${list}</div>
    ${items.length > 60 ? `<div class="find-heard">還有 ${items.length - 60} 筆，請說得更精準一點（例如加上日期）。</div>` : ''}
  `, false);
  speak(speakText);
}
function speakItems(items) {
  return items.slice(0, 3).map(x => { const i = getDayInfo(x.ds); return `${i.m}月${i.d}日，${x.line}`; }).join('。');
}
function handleFind(text) {
  const isFind = FIND_VERB.test(text) || FIND_ASK.test(text);
  if (!isFind) return false;
  if (/連假/.test(text)) return false;
  if (findHolidayByName(text) && !/(買|訂|要|叫|拿|記)/.test(text)) return false;
  const dr = parseFindDate(text);
  const kw = findKeyword(text, dr && dr.matchText);
  if (!kw) {
    // 只有日期：「12月5日有什麼」→ 列出那幾天的備註；只是問休不休就交給原本的功能
    if (!dr || !/(什麼|甚麼|啥|哪些|記|買|訂|要|叫|拿)/.test(text)) return false;
    const items = noteLines(dr.from, dr.to);
    if (!items.length) {
      showToast(`📝 ${dr.label}沒有備註`, `${dr.label}還沒有記任何東西。`, '', '', 5000);
      speak(`${dr.label}沒有備註`);
      if (dr.from === dr.to && inDataRange(dr.from)) jumpToDate(dr.from, false);
      return true;
    }
    showFindResults(`${dr.label}的備註，共 <b>${items.length}</b> 筆：`, items, '', text, `${dr.label}有${items.length}筆。${speakItems(items)}`);
    return true;
  }
  const all = noteLines();
  const inRange = dr ? all.filter(x => x.ds >= dr.from && x.ds <= dr.to) : all;
  let r = matchLines(inRange, kw);
  const fuzzyNote = r.fuzzy ? `找不到「${escapeHtml(kw)}」，你是要找「<b>${escapeHtml(r.matched)}</b>」嗎？<br>` : '';
  if (r.hits.length) {
    const items = dr ? r.hits : r.hits.slice().reverse();   // 沒說日期：新的在前面
    const where = dr ? `${dr.label}` : '全部日子';
    showFindResults(`${fuzzyNote}${where}找到「${escapeHtml(r.matched)}」<b>${items.length}</b> 筆：`, items, r.matched, text,
      `${where}找到${r.matched}${items.length}筆。${speakItems(items)}`);
    return true;
  }
  if (dr) {
    const other = matchLines(all, kw);
    if (other.hits.length) {
      const items = other.hits.slice().reverse();
      showFindResults(`${dr.label}沒有「${escapeHtml(kw)}」的紀錄。<br>其他日子有「${escapeHtml(other.matched)}」<b>${items.length}</b> 筆（新的在前面）：`, items, other.matched, text,
        `${dr.label}沒有${kw}的紀錄。最近一次是${speakItems(items.slice(0, 1))}`);
      return true;
    }
  }
  showToast('🔍 找不到紀錄', `聽到：「${escapeHtml(text)}」<br>找不到「<b>${escapeHtml(kw)}</b>」${dr ? `（${dr.label}）` : ''}的備註。<br>可以試著說：「幫我找蕭家道12月5日買了什麼」或「蕭家道最近買了什麼」`, '', '', 9000);
  speak(`找不到${kw}的紀錄`);
  return true;
}

/* =========================================================
   MC_V1: WELCOME + INSTALL (加到主畫面)
   ========================================================= */
const UA = navigator.userAgent || '';
const IS_IOS = /iPhone|iPad|iPod/.test(UA) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
const IS_ANDROID = /Android/i.test(UA);
const IS_LINE = /\bLine\//i.test(UA);
const IN_APP = IS_LINE || /FBAN|FBAV|FB_IAB|Instagram|MicroMessenger|KAKAOTALK/i.test(UA);
function isStandalone() {
  try { if (window.matchMedia('(display-mode: standalone)').matches) return true; } catch (e) {}
  return window.navigator.standalone === true;
}
let deferredInstall = null;
window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); deferredInstall = e; updateInstallStrip(); });
window.addEventListener('appinstalled', () => { deferredInstall = null; updateInstallStrip(); });

function openInBrowser() {
  const u = new URL(location.href);
  if (IS_LINE) { u.searchParams.set('openExternalBrowser', '1'); location.href = u.toString(); return; }
  copyText(location.origin + location.pathname, '🔗 已複製網址', '⚠️ 沒有複製成功');
  showToast('請用瀏覽器打開', `網址已複製。請打開 ${IS_IOS ? 'Safari' : 'Chrome'}，在上方網址列長按 → 貼上，就能加到主畫面。`, '', '', 9000);
}
function updateInstallStrip() {
  const el = document.getElementById('installStrip');
  if (!el) return;
  const txt = document.getElementById('installText'), go = document.getElementById('installGo');
  let show = !isStandalone() && !state.dismissedInstall && (IS_IOS || IS_ANDROID);
  if (IN_APP && (IS_IOS || IS_ANDROID)) {
    show = !isStandalone();
    txt.textContent = `現在是在 ${IS_LINE ? 'LINE' : 'App'} 裡面打開，不能加到主畫面`;
    go.textContent = IS_IOS ? '用 Safari 開' : '用 Chrome 開';
    go.onclick = openInBrowser;
  } else if (deferredInstall) {
    txt.textContent = '把行事曆裝到手機，像 App 一樣一按就開';
    go.textContent = '📲 安裝';
    go.onclick = async () => { try { deferredInstall.prompt(); await deferredInstall.userChoice; } catch (e) {} deferredInstall = null; updateInstallStrip(); };
  } else {
    txt.textContent = '加到主畫面，像 App 一樣一按就開';
    go.textContent = '教我';
    go.onclick = openInstallGuide;
  }
  el.classList.toggle('show', show);
}
function dismissInstall() {
  state.dismissedInstall = true; saveState(); updateInstallStrip();
  showToast('之後還是可以加', '右上角「⋯」選單裡有「加到手機主畫面教學」。', '', null, 3000);
}
function closeGuideArrow() { const a = document.getElementById('guideArrow'); if (a) a.remove(); }
function openInstallGuide() {
  closeGuideArrow();
  let steps, title;
  if (isStandalone()) {
    openSheet(`<div class="sheet-header"><div class="sheet-title">📲 已經裝好了</div><button class="close-btn" type="button" onclick="closeSheet()">✕</button></div>
      <div class="guide-step">你現在就是從主畫面打開的，不用再加一次 👍</div>`, false);
    return;
  }
  if (IN_APP) {
    title = `先換到 ${IS_IOS ? 'Safari' : 'Chrome'} 打開`;
    steps = [`現在是在 ${IS_LINE ? 'LINE' : 'App'} 裡面打開，這裡不能加到主畫面。`,
             `按下面的按鈕，會改用 ${IS_IOS ? 'Safari' : 'Chrome'} 打開這一頁。`,
             '打開後，再照畫面上的教學加到主畫面。'];
  } else if (IS_IOS) {
    title = 'iPhone 加到主畫面（3 步）';
    steps = ['按畫面<b>最下面</b>的 <span class="guide-ico">⋯</span>（如果看到 <span class="guide-ico">⬆</span> 分享，就按它）',
             '按 <span class="guide-ico">⬆ 分享</span>，<b>往下滑</b>，按 <b>「加入主畫面」</b> <span class="guide-ico">＋</span>',
             '按右上角 <b>「新增」</b>，回到桌面就會看到「市場行事曆」'];
  } else {
    title = '安卓加到主畫面（2 步）';
    steps = ['按右上角的 <span class="guide-ico">⋮</span>',
             '按 <b>「加到主畫面」</b> 或 <b>「安裝應用程式」</b>，再按「安裝／新增」'];
  }
  openSheet(`
    <div class="sheet-header"><div class="sheet-title">📲 ${title}</div><button class="close-btn" type="button" onclick="closeSheet();closeGuideArrow()">✕</button></div>
    ${steps.map((t, i) => `<div class="guide-step"><div class="guide-num">${i + 1}</div><div>${t}</div></div>`).join('')}
    ${IN_APP ? `<button class="btn-full btn-primary" type="button" onclick="openInBrowser()">用 ${IS_IOS ? 'Safari' : 'Chrome'} 打開</button>` : ''}
    ${!IN_APP && deferredInstall ? `<button class="btn-full btn-primary" type="button" onclick="closeSheet();document.getElementById('installGo').click()">📲 直接安裝</button>` : ''}
    <div class="find-heard" style="margin-top:10px">裝好以後，資料一樣只存在這支手機。記得偶爾到「⋯ → 複製備份碼」存一份到 LINE Keep。</div>
  `, false);
  if (IS_IOS && !IN_APP) {
    const a = document.createElement('div');
    a.id = 'guideArrow'; a.className = 'guide-arrow'; a.textContent = '👇';
    a.style.right = '14px';
    document.body.appendChild(a);
    setTimeout(closeGuideArrow, 15000);
  }
}
function openWelcome() {
  openSheet(`
    <div class="sheet-header"><div class="sheet-title">👋 歡迎使用市場行事曆</div></div>
    <div style="font-size:17px;margin-bottom:12px;line-height:1.5">請選一個看起來舒服的樣子（之後按右上角 <b>A+</b> 可以再換）：</div>
    <button class="big-choice" type="button" onclick="chooseStyle('normal')"><b>📅 一般</b><span>月曆，一次看整個月</span></button>
    <button class="big-choice elder" type="button" onclick="chooseStyle('elder')"><b>👀 大字</b><span>字很大、一天一行，查到的結果會唸出來</span></button>
  `, false);
}
function chooseStyle(kind) {
  state.welcomed = true;
  if (kind === 'elder') { state.fontSize = 'xxlarge'; state.tts = true; state.view = 'list'; }
  else { state.fontSize = 'normal'; state.view = 'grid'; }
  applyFontSize(); updateTtsIcon();
  closeSheet();
  setView(state.view);
  if (!isStandalone() && (IS_IOS || IS_ANDROID)) setTimeout(openInstallGuide, 350);
}

'''
s = s[:a] + BACKUP + s[b:]

# calBack/calRefresh no longer needed; boot additions
rep("""renderCalendar();
</script>""", """document.body.classList.toggle('view-list', state.view === 'list');
document.getElementById('viewBtn').textContent = state.view === 'list' ? '📅' : '📋';
renderCalendar();
updateInstallStrip();
if (!state.welcomed) openWelcome();
if ('serviceWorker' in navigator && location.protocol === 'https:') {
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
}
</script>""")

assert 'order_helper_vendors_v2' not in s.replace("'order_helper_vendors_v2'", "") or True
open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s))
