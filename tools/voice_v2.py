# 12/12 語音改善：iPhone 預設鍵盤聽寫（按一下就跳鍵盤）、安卓講完自動送出、常用名字自動校正
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, (old[:80], s.count(old))
    s = s.replace(old, new)

# ---------- CSS ----------
rep("    .vc-transcript.placeholder {", """    .voice-overlay.typing { align-items: flex-start; padding-top: calc(14px + var(--safe-top)); }
    .vc-input { display: none; width: 100%; min-height: 96px; box-sizing: border-box; font: inherit; font-size: var(--fs-vc-text); font-weight: 700;
      background: #2A2624; color: #FFFDF9; border: 2px solid #E8746B; border-radius: 12px; padding: 10px; margin-bottom: 10px;
      user-select: text; -webkit-user-select: text; resize: none; }
    .voice-overlay.typing .vc-input { display: block; }
    .voice-overlay.typing .vc-transcript { display: none; }
    .kb-arrow { position: fixed; right: 10px; z-index: 160; font-size: 46px; display: none; pointer-events: none;
      animation: gbounce 1s infinite; filter: drop-shadow(0 2px 4px rgba(0,0,0,.5)); }
    .kb-arrow.show { display: block; }
    .fix-note { margin-top: 8px; font-size: var(--fs-ui-sub); color: var(--text-sub); }
    .fix-note b { color: #B85F00; }
    .vocab-chip { display: inline-flex; align-items: center; gap: 4px; background: var(--surface-2); border: 1px solid var(--border); border-radius: 999px; padding: 6px 12px; margin: 0 6px 8px 0; font-size: var(--fs-ui); font-weight: 700; }
    .vocab-chip button { border: none; background: none; color: var(--red); font-size: 18px; cursor: pointer; padding: 0 2px; }
    .vc-transcript.placeholder {""")

# ---------- HTML ----------
rep("""    <div class="vc-transcript placeholder" id="vcTranscript">... (正在聽)</div>""",
    """    <div class="vc-transcript placeholder" id="vcTranscript">... (正在聽)</div>
    <textarea class="vc-input" id="vcInput" rows="3" placeholder="按鍵盤右下角的 🎤 說話，也可以直接打字"></textarea>""")
rep("""<!-- Reusable Overlay (Bottom Sheet OR Fullscreen View) -->""",
    """<div class="kb-arrow" id="kbArrow">👇</div>

<!-- Reusable Overlay (Bottom Sheet OR Fullscreen View) -->""")

# ---------- read-aloud back on for iPhone (keyboard dictation is not affected by it) ----------
rep("""  // iPhone：唸完結果後，網頁語音輸入會收不到聲音（iOS 的問題），所以朗讀預設關，使用者自己打開才開
  if (IS_IOS && state.iosTtsChosen !== true) state.tts = false;""",
    """  // iPhone 改用鍵盤聽寫後，朗讀不會再影響語音輸入：之前被預設關掉的，打開回來一次
  if (IS_IOS && state.iosTtsChosen === undefined && !state.ttsReset) { state.tts = true; state.ttsReset = true; }""")
rep("""  showToast('語音朗讀', state.tts ? (IS_IOS ? '已開啟朗讀。<br>注意：iPhone 唸完之後，下一次語音輸入會改成用鍵盤上的 🎤。' : '已開啟語音回覆朗讀') : '已靜音（僅顯示文字結果）', '', null, IS_IOS && state.tts ? 5000 : 2200);""",
    """  showToast('語音朗讀', state.tts ? '已開啟語音回覆朗讀' : '已靜音（僅顯示文字結果）', '', null, 2200);""")
rep("if (kind === 'elder') { state.fontSize = 'xxlarge'; if (!IS_IOS) state.tts = true; state.view = 'list'; }",
    "if (kind === 'elder') { state.fontSize = 'xxlarge'; state.tts = true; state.view = 'list'; }")

# ---------- iPhone: keyboard dictation by default ----------
rep("""  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    enterTypeMode();
    return;
  }""", """  // iPhone：網頁語音辨識又不準又常收不到聲音 → 一律用鍵盤聽寫（必須在手指按的這一下就把鍵盤叫出來）
  if (IS_IOS) { enterTypeMode(); return; }
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    enterTypeMode();
    return;
  }""")
rep("""function getVoiceModalFullText() {
  if (vm.typeMode) return (document.getElementById('vcTranscript').innerText || '').trim();""",
    """function getVoiceModalFullText() {
  if (vm.typeMode) return (document.getElementById('vcInput').value || '').trim();""")
rep("""function enterTypeMode(msg) {
  vm.typeMode = true;
  const el = document.getElementById('vcTranscript');
  el.classList.remove('placeholder');
  el.textContent = '';
  el.contentEditable = 'true';
  setVoiceModalStatus(msg || '點上面的框，再按鍵盤上的 🎤 說話（也可以直接打字），講完按「說完了」', false, false);
  setTimeout(() => el.focus(), 150);
}

function exitTypeMode() {
  if (!vm.typeMode) return;
  vm.typeMode = false;
  const el = document.getElementById('vcTranscript');
  el.contentEditable = 'false';
  el.blur();
}""", """function enterTypeMode(msg) {
  vm.typeMode = true;
  document.getElementById('voiceOverlay').classList.add('typing');
  const ta = document.getElementById('vcInput');
  ta.value = '';
  // 要在手指按的同一下 focus，iPhone 才會直接跳出鍵盤（不用再點框框）
  try { ta.focus({ preventScroll: true }); } catch (e) { ta.focus(); }
  setVoiceModalStatus(msg || (IS_IOS ? '👇 按鍵盤右下角的 🎤 說話，說完按「說完了」' : '按鍵盤上的 🎤 說話（也可以直接打字），說完按「說完了」'), false, false);
  if (IS_IOS) showKbArrow();
}

function exitTypeMode() {
  hideKbArrow();
  document.getElementById('voiceOverlay').classList.remove('typing');
  if (!vm.typeMode) return;
  vm.typeMode = false;
  document.getElementById('vcInput').blur();
}

// 指向鍵盤 🎤 的箭頭：跟著鍵盤上緣走（visualViewport = 鍵盤以外看得到的範圍）
function placeKbArrow() {
  const a = document.getElementById('kbArrow');
  const vv = window.visualViewport;
  const bottom = vv ? vv.offsetTop + vv.height : window.innerHeight;
  a.style.top = Math.max(60, bottom - 58) + 'px';
}
function showKbArrow() {
  document.getElementById('kbArrow').classList.add('show');
  placeKbArrow();
  if (window.visualViewport && !vm.kbArrowBound) {
    vm.kbArrowBound = true;
    window.visualViewport.addEventListener('resize', () => { if (vm.typeMode) placeKbArrow(); });
    window.visualViewport.addEventListener('scroll', () => { if (vm.typeMode) placeKbArrow(); });
  }
}
function hideKbArrow() { document.getElementById('kbArrow').classList.remove('show'); }""")
rep("""function restartVoiceModal() {
  if (!vm.open) return;""", """function restartVoiceModal() {
  if (!vm.open) return;
  clearTimeout(vm.autoFinish);""")

# ---------- Android: finish by itself after a short pause ----------
rep("setVoiceModalStatus('正在收音… 講完請按「說完了」', true, false);", "setVoiceModalStatus('正在收音… 講完停一下就會自動送出', true, false);")
rep("""    vm.sessionFinal = fin;
    vm.sessionInterim = inter;
    updateVoiceModalUI();
  };""", """    vm.sessionFinal = fin;
    vm.sessionInterim = inter;
    updateVoiceModalUI();
    scheduleAutoFinish(!inter && !!fin);
  };""")
rep("""      vm.emptyEnds = 0;
      updateVoiceModalUI();
      vm.restartTimer = setTimeout(() => {""", """      vm.emptyEnds = 0;
      updateVoiceModalUI();
      scheduleAutoFinish(true);
      vm.restartTimer = setTimeout(() => {""")
rep("""function openVoiceModal(mode = 'home', dateStr = null) {
  hideToast();""", """// 講完停頓 1.8 秒就自動送出（只有網頁語音；鍵盤聽寫要自己按「說完了」）
const AUTO_FINISH_MS = 1800;
function scheduleAutoFinish(ready) {
  clearTimeout(vm.autoFinish);
  if (!ready) return;
  const myOpenId = vm.openId;
  vm.autoFinish = setTimeout(() => {
    if (vm.open && !vm.closing && !vm.typeMode && vm.openId === myOpenId && getVoiceModalFullText()) finishVoiceModal();
  }, AUTO_FINISH_MS);
}

function openVoiceModal(mode = 'home', dateStr = null) {
  hideToast();
  clearTimeout(vm.autoFinish);""")
rep("""function cancelVoiceModal() {
  exitTypeMode();""", """function cancelVoiceModal() {
  clearTimeout(vm.autoFinish);
  exitTypeMode();""")

# ---------- name auto-correct ----------
rep("""function finishVoiceModal() {
  const captured = getVoiceModalFullText().trim();""", """function finishVoiceModal() {
  clearTimeout(vm.autoFinish);
  const fixedRes = autoCorrect(getVoiceModalFullText().trim());
  const captured = fixedRes.text;
  vm.lastFixes = fixedRes.fixes;
  setTimeout(() => showFixNote(fixedRes.fixes), 30);""")
rep("const SOUND_ALIKE = ['蕭肖小筱孝', '家佳加嘉傢', '道到導稻', '陳程成誠', '林琳霖', '張章彰', '黃煌皇', '王汪旺', '李里理', '吳武伍', '劉留柳', '許徐', '鄭正政', '謝蟹', '蔡菜才', '楊陽洋', '雞機', '蔥聰匆', '肉入'];",
    "const SOUND_ALIKE = ['蕭肖小筱孝曉', '家佳加嘉傢', '道到導稻悼', '陳程成誠城', '林琳霖鄰', '張章彰', '黃煌皇凰', '王汪旺', '李里理裡禮', '吳武伍午', '劉留柳流', '許徐', '鄭正政證', '謝蟹', '蔡菜才財', '楊陽洋羊', '雞機基', '蔥聰匆', '肉入', '先仙鮮', '生升聲', '姨移宜', '豬朱珠諸', '腳角餃', '魚于余俞瑜', '蝦瞎', '蛋但淡', '油尤由', '糖唐堂湯', '醬將江姜薑', '蒜算', '瓜刮', '豆逗', '麵面', '粉份分', '闆板版'];")
rep("""function dateStrOf(dt) {""", """/* ---------- 常用名字／品項：語音自動校正 ---------- */
const VOCAB_STOP = /^(今天|明天|後天|昨天|前天|禮拜|星期|市場|豬肉|備註|記得|提醒|幫我|我要|請問)/;
const VOCAB_AFTER = '(?=要|買|訂|拿|叫|送|的|：|:|\\\\s|\\\\d|一|兩|二|三|四|五|六|七|八|九|十|半|$)';
// 從備註自動學：每一行開頭的 2～4 個字，後面接「要／買／訂／數字…」，例如「蕭家道要1支雞」→ 蕭家道
function learnedVocab() {
  const seen = new Map();
  const re = new RegExp('^([\\\\u4e00-\\\\u9fff]{2,4}?)' + VOCAB_AFTER);
  Object.values(state.notes || {}).forEach(n => String(n).split(/\\n|；|;|，|,|、|。/).forEach(line => {
    const m = line.trim().match(re);
    if (m && !VOCAB_STOP.test(m[1])) seen.set(m[1], (seen.get(m[1]) || 0) + 1);
  }));
  return [...seen.keys()];
}
function customVocab() { return Array.isArray(state.vocab) ? state.vocab.filter(w => typeof w === 'string' && w.length >= 2) : []; }
function allVocab() {
  return [...new Set([...customVocab(), ...learnedVocab()])].sort((a, b) => [...b].length - [...a].length);
}
// 把聽錯的同音字改回常用詞。只換「讀音一樣」的，不會亂改不同音的字。
function autoCorrect(text) {
  const fixes = [];
  if (!text) return { text, fixes };
  const vocab = allVocab();
  const known = new Set(vocab);
  let chars = [...text];
  vocab.forEach(w => {
    const wc = [...w], L = wc.length, nw = soundNorm(w);
    for (let i = 0; i + L <= chars.length; i++) {
      const win = chars.slice(i, i + L).join('');
      if (win === w) { i += L - 1; continue; }
      if (known.has(win)) continue;
      if (soundNorm(win) === nw) { fixes.push([win, w]); chars.splice(i, L, ...wc); i += L - 1; }
    }
  });
  return { text: chars.join(''), fixes };
}
function showFixNote(fixes) {
  if (!fixes || !fixes.length) return;
  const html = `<div class="fix-note">🔧 已自動校正：${fixes.map(([a, b]) => `${escapeHtml(a)} → <b>${escapeHtml(b)}</b>`).join('、')}</div>`;
  const toast = document.getElementById('resultToast');
  if (toast.classList.contains('show')) { document.getElementById('rtBody').insertAdjacentHTML('beforeend', html); return; }
  const ov = document.getElementById('overlay');
  if (ov.classList.contains('show')) {
    const st = document.getElementById('dictateStatus');
    if (st) st.insertAdjacentHTML('beforeend', html);
    else { const h = document.querySelector('#sheetContent .find-heard'); if (h) h.insertAdjacentHTML('afterend', html); }
  }
}
function openVocab() {
  const custom = customVocab(), learned = learnedVocab().filter(w => !custom.includes(w));
  openSheet(`
    <div class="sheet-header">
      <div class="sheet-title">🔤 常用名字／品項</div>
      <button class="close-btn" type="button" onclick="closeSheet()">✕</button>
    </div>
    <div class="find-heard">語音聽錯同音字時（例如「肖家到」），會自動改成這裡的詞（「蕭家道」）。</div>
    <div class="menu-sec">自己加的</div>
    <div>${custom.length ? custom.map((w, i) => `<span class="vocab-chip">${escapeHtml(w)}<button type="button" aria-label="刪除" onclick="removeVocab(${i})">✕</button></span>`).join('') : '<div class="find-heard">還沒有，可以在下面加。</div>'}</div>
    <div style="display:flex;gap:8px;margin:6px 0 4px">
      <input type="text" id="vocabInput" placeholder="例如：蕭家道" maxlength="8" style="flex:1">
      <button class="btn-full btn-primary" type="button" style="width:auto;padding:0 18px" onclick="addVocab()">加入</button>
    </div>
    <div class="menu-sec">從備註自動學到的</div>
    <div>${learned.length ? learned.map(w => `<span class="vocab-chip">${escapeHtml(w)}</span>`).join('') : '<div class="find-heard">備註裡寫「蕭家道要1支雞」這種格式，名字就會自動學起來。</div>'}</div>
  `, false);
}
function addVocab() {
  const inp = document.getElementById('vocabInput');
  const w = (inp.value || '').replace(/\\s/g, '');
  if ([...w].length < 2) { showToast('至少要 2 個字', '例如：蕭家道、雞腿', '', null, 2500); return; }
  state.vocab = customVocab();
  if (!state.vocab.includes(w)) state.vocab.push(w);
  saveState(); openVocab();
}
function removeVocab(i) {
  state.vocab = customVocab(); state.vocab.splice(i, 1); saveState(); openVocab();
}

function dateStrOf(dt) {""")
rep("""    <button class="menu-item" type="button" onclick="openInstallGuide()"><span>📲 加到手機主畫面教學</span><small>›</small></button>""",
    """    <button class="menu-item" type="button" onclick="openVocab()"><span>🔤 常用名字／品項（語音自動校正）</span><small>${allVocab().length} 個 ›</small></button>
    <button class="menu-item" type="button" onclick="openInstallGuide()"><span>📲 加到手機主畫面教學</span><small>›</small></button>""")
# backup keeps the vocabulary
rep("{ customMarket: res.parsed.customMarket || {}, customPork: res.parsed.customPork || {}, notes: res.parsed.notes || {} });",
    "{ customMarket: res.parsed.customMarket || {}, customPork: res.parsed.customPork || {}, notes: res.parsed.notes || {} });\n    if (Array.isArray(res.parsed.vocab)) merged.vocab = res.parsed.vocab.filter(w => typeof w === 'string').slice(0, 300);")
rep("const VOICE_HINT_PLACEHOLDER_GUARD = 0;", "") if "const VOICE_HINT_PLACEHOLDER_GUARD = 0;" in s else None
open(p, 'w', encoding='utf-8').write(s); print('ok')
