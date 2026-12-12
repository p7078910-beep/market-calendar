# 12/12 iPhone 實機回饋：安裝教學符合 iOS 26 Safari；語音第二次失效（朗讀後 iOS 收不到音）
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)

# --- speech: remember TTS used; iOS defaults TTS off ---
rep("""    window.speechSynthesis.speak(u);
  } catch(e) {}
}""", """    window.speechSynthesis.speak(u);
    ttsUsedThisPage = true;
  } catch(e) {}
}""")
rep("function speak(text) {", "let ttsUsedThisPage = false;\nfunction speak(text) {")
rep("""  if (!FONT_KEYS.includes(state.fontSize)) state.fontSize = 'normal';""",
    """  if (!FONT_KEYS.includes(state.fontSize)) state.fontSize = 'normal';
  // iPhone：唸完結果後，網頁語音輸入會收不到聲音（iOS 的問題），所以朗讀預設關，使用者自己打開才開
  if (IS_IOS && state.iosTtsChosen !== true) state.tts = false;""")
rep("""function toggleTTS() {
  state.tts = !state.tts;
  updateTtsIcon();
  saveState();
  showToast('語音朗讀', state.tts ? '已開啟語音回覆朗讀' : '已靜音（僅顯示文字結果）', '', null, 2200);""",
    """function toggleTTS() {
  state.tts = !state.tts;
  if (IS_IOS) state.iosTtsChosen = state.tts;
  updateTtsIcon();
  saveState();
  showToast('語音朗讀', state.tts ? (IS_IOS ? '已開啟朗讀。<br>注意：iPhone 唸完之後，下一次語音輸入會改成用鍵盤上的 🎤。' : '已開啟語音回覆朗讀') : '已靜音（僅顯示文字結果）', '', null, IS_IOS && state.tts ? 5000 : 2200);""")
rep("if (kind === 'elder') { state.fontSize = 'xxlarge'; state.tts = true; state.view = 'list'; }",
    "if (kind === 'elder') { state.fontSize = 'xxlarge'; if (!IS_IOS) state.tts = true; state.view = 'list'; }")

# --- iOS recognition: one phrase at a time, watchdog → keyboard mic ---
rep("""  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    enterTypeMode();
    return;
  }""", """  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    enterTypeMode();
    return;
  }
  if (IS_IOS && (ttsUsedThisPage || vm.iosDead)) {
    enterTypeMode('iPhone 這次請改用鍵盤：點上面的框，按鍵盤右下角的 🎤 說話，講完按「說完了」');
    return;
  }""")
rep("""  rec.continuous = true;
  rec.interimResults = true;""", """  rec.continuous = !IS_IOS;   // iPhone 連續收音容易卡住，一次收一句
  rec.interimResults = true;""")
rep("""  rec.onresult = e => {
    if (!vm.open || vm.closing) return;""", """  rec.onresult = e => {
    if (!vm.open || vm.closing) return;
    clearTimeout(vm.iosWatch);""")
rep("""  vm.rec = rec;
  setVoiceModalStatus('正在啟動麥克風…', true, false);""", """  vm.rec = rec;
  setVoiceModalStatus('正在啟動麥克風…', true, false);
  clearTimeout(vm.iosWatch);
  if (IS_IOS) {
    // iPhone 有時候麥克風開了卻收不到聲音：8 秒都沒聽到就改用鍵盤麥克風
    vm.iosWatch = setTimeout(() => {
      if (!vm.open || vm.closing || vm.rec !== rec) return;
      if (getVoiceModalFullText()) return;
      vm.iosDead = true;
      stopVoiceRecInstance();
      enterTypeMode('iPhone 沒收到聲音，改用鍵盤：點上面的框，按鍵盤右下角的 🎤 說話，講完按「說完了」');
    }, 8000);
  }""")
rep("""function enterTypeMode() {
  vm.typeMode = true;""", """function enterTypeMode(msg) {
  vm.typeMode = true;""")
rep("""  setVoiceModalStatus('點上面的框，再按鍵盤上的 🎤 說話（也可以直接打字），講完按「說完了」', false, false);""",
    """  setVoiceModalStatus(msg || '點上面的框，再按鍵盤上的 🎤 說話（也可以直接打字），講完按「說完了」', false, false);""")

# --- iPhone install guide: match real Safari (iOS 26: ☰ left of address bar) ---
rep("""  } else if (IS_IOS) {
    title = 'iPhone 加到主畫面（3 步）';
    steps = ['按畫面<b>最下面</b>的 <span class="guide-ico">⋯</span>（如果看到 <span class="guide-ico">⬆</span> 分享，就按它）',
             '按 <span class="guide-ico">⬆ 分享</span>，<b>往下滑</b>，按 <b>「加入主畫面」</b> <span class="guide-ico">＋</span>',
             '按右上角 <b>「新增」</b>，回到桌面就會看到「市場行事曆」'];""",
    """  } else if (IS_IOS && IOS_NEW_SAFARI) {
    title = 'iPhone 加到主畫面（4 步）';
    steps = ['按最下面網址列<b>左邊</b>的 <span class="guide-ico">☰</span>（手指指的地方）',
             '按第一個 <b>「分享」</b> <span class="guide-ico">⬆</span>',
             '按 <b>「檢視更多」</b> <span class="guide-ico">⌄</span>，再按 <b>「加入主畫面」</b> <span class="guide-ico">＋</span>',
             '按右上角 <b>「新增」</b>，回到桌面就會看到「市場行事曆」'];
  } else if (IS_IOS) {
    title = 'iPhone 加到主畫面（3 步）';
    steps = ['按最下面<b>中間</b>的 <span class="guide-ico">⬆</span> 分享（手指指的地方）',
             '<b>往下滑</b>，按 <b>「加入主畫面」</b> <span class="guide-ico">＋</span>',
             '按右上角 <b>「新增」</b>，回到桌面就會看到「市場行事曆」'];""")
rep("""    a.style.right = '14px';""", """    a.style.left = IOS_NEW_SAFARI ? 'calc(27% - 27px)' : 'calc(50% - 27px)';""")
rep("""const IS_ANDROID = /Android/i.test(UA);""", """const IS_ANDROID = /Android/i.test(UA);
// iOS 26 起 Safari 的分享改放在網址列左邊的 ☰ 裡
const IOS_NEW_SAFARI = IS_IOS && (parseInt((UA.match(/Version\\/(\\d+)/) || [])[1] || '0', 10) >= 26);""")
open(p, 'w', encoding='utf-8').write(s); print('ok')
