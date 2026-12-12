import asyncio, subprocess, time, json, sys
from playwright.async_api import async_playwright
W = sys.argv[1] if len(sys.argv) > 1 else '/tmp/mc'
OUT = '/mnt/project-files/market-calendar-2026-12-12'
srv = subprocess.Popen(['python3','-m','http.server','8781','-d',W],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1)
R=[]
def check(n,c): R.append(('PASS' if c else 'FAIL',n)); print(R[-1])
IOS='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
IOS_LINE=IOS.replace('Safari/604.1','Safari Line/14.5.0')
AND='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36'
async def newpage(b, ua, init=''):
    ctx = await b.new_context(viewport={'width':390,'height':844}, user_agent=ua, has_touch=True, is_mobile=True)
    if init: await ctx.add_init_script(init)
    page = await ctx.new_page(); errs=[]
    page.on('pageerror', lambda e: errs.append(str(e)))
    await page.clock.install(time='2026-12-12T10:00:00')
    await page.goto('http://localhost:8781/index.html'); await page.wait_for_timeout(600)
    return ctx, page, errs
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx, page, errs = await newpage(b, IOS, "window.speechSynthesis && (window.speechSynthesis.speak=(u)=>{window.__spoken=(window.__spoken||[]);window.__spoken.push(u.text)});")
    check('welcome shown', await page.is_visible('text=歡迎使用市場行事曆'))
    await page.screenshot(path=f'{OUT}/s1_welcome.png')
    await page.click('.big-choice.elder'); await page.wait_for_timeout(600)
    check('elder: xxlarge font', await page.evaluate("document.documentElement.dataset.font")=='xxlarge')
    check('elder: list view', await page.evaluate("document.body.classList.contains('view-list')") and await page.locator('.lrow').count()==31)
    check('iOS guide opened', await page.is_visible('text=iPhone 加到主畫面') and await page.locator('#guideArrow').count()==1)
    await page.screenshot(path=f'{OUT}/s2_ios_guide.png')
    await page.click('.sheet .close-btn'); await page.wait_for_timeout(300)
    check('install strip on iOS', await page.is_visible('#installStrip') and '教我' in await page.inner_text('#installGo'))
    check('today row marked', await page.locator('.lrow.today[data-date="2026-12-12"]').count()==1)
    # add notes by voice text
    for t in ['12月5日蕭家道要1支雞','12月5日王先生要豬腳','12月10日蕭家道買蔥兩把','12月4日蕭家道要雞腿']:
        await page.evaluate(f"handleCommand({json.dumps(t)})"); await page.wait_for_timeout(150)
    notes = await page.evaluate("state.notes")
    check('notes saved', notes.get('2026-12-05')=='蕭家道要1支雞\n王先生要豬腳' and notes.get('2026-12-10')=='蕭家道買蔥兩把')
    await page.evaluate("hideToast()")
    await page.screenshot(path=f'{OUT}/s3_list.png')
    before = json.dumps(notes, ensure_ascii=False)
    async def find(t):
        await page.evaluate("closeSheet();hideToast()")
        await page.evaluate(f"handleCommand({json.dumps(t)})"); await page.wait_for_timeout(250)
        sheet = await page.inner_text('#sheetContent') if await page.is_visible('#overlay') else ''
        toast = await page.inner_text('#resultToast') if await page.is_visible('#resultToast') else ''
        return sheet, toast
    sh, to = await find('幫我找蕭家道12月5日買了什麼')
    check('find name+date: 1 hit', '1</b> 筆' in await page.inner_html('#sheetContent') and '蕭家道要1支雞' in sh and '王先生' not in sh)
    check('find did NOT save a note', json.dumps(await page.evaluate("state.notes"), ensure_ascii=False)==before)
    await page.screenshot(path=f'{OUT}/s4_find.png')
    sh, to = await find('蕭家道最近買了什麼')
    items = await page.locator('.find-item .fd').all_inner_texts()
    check('find name only: 3 hits newest first', len(items)==3 and items[0].startswith('12/10'))
    sh, to = await find('12月5日有什麼')
    check('find date only: 2 lines', await page.locator('.find-item').count()==2)
    sh, to = await find('幫我找肖家道')
    check('fuzzy sound-alike', '你是要找' in sh and await page.locator('.find-item').count()==3)
    sh, to = await find('幫我找蕭佳到買了什麼')
    check('fuzzy 2 sound-alikes', await page.locator('.find-item').count()==3)
    sh, to = await find('幫我找蕭家道12月6日買了什麼')
    check('no hit on date → other days', '12月6日沒有' in sh and await page.locator('.find-item').count()==3)
    sh, to = await find('上禮拜五蕭家道買了什麼')
    check('relative date 上禮拜五 = 12/4', await page.locator('.find-item').count()==1 and '雞腿' in sh)
    sh, to = await find('這個月蕭家道訂了什麼')
    check('this month range', await page.locator('.find-item').count()==3)
    sh, to = await find('幫我找蕭家倒')
    check('fuzzy one wrong char (surname right)', await page.locator('.find-item').count()==3)
    sh, to = await find('幫我找林先生')
    check('not found toast', '找不到' in to and not sh)
    sh, to = await find('冬至是哪一天')
    check('冬至 still answered by holiday', '冬至' in to and not sh)
    sh, to = await find('12月5號有休假嗎')
    check('day status query still works', '2026年12月5日' in to)
    check('spoken result', any('找到' in x for x in (await page.evaluate("window.__spoken||[]"))))
    check('notes unchanged after all finds', json.dumps(await page.evaluate("state.notes"), ensure_ascii=False)==before)
    # typed search covers Dec 2026
    await page.evaluate("closeSheet();hideToast();openSearch()"); await page.wait_for_timeout(200)
    await page.fill('#searchInput','蕭家道'); await page.wait_for_timeout(200)
    check('typed search finds Dec 2026 notes', await page.locator('#searchResults .search-item').count()>=3)
    await page.evaluate("closeSheet()")
    # font cycle has 超大
    await page.evaluate("setFontSize('xlarge')"); await page.click('#fontBtn'); await page.wait_for_timeout(100)
    check('A+ cycles to 超大', await page.inner_text('#fontBtnLabel')=='超大')
    # grid view toggle
    await page.evaluate("hideToast()"); await page.click('#viewBtn'); await page.wait_for_timeout(200)
    check('toggle to grid', not await page.evaluate("document.body.classList.contains('view-list')") and await page.is_visible('#calGrid'))
    await page.evaluate("hideToast()"); await page.screenshot(path=f'{OUT}/s5_grid_xxl.png')
    # backup round trip
    payload = await page.evaluate("makeBackupPayload()")
    check('no errors iOS', not errs); print(errs)
    await ctx.close()
    # restore in fresh phone + old order-app backup
    ctx, page, errs = await newpage(b, AND)
    await page.click('.big-choice:not(.elder)'); await page.wait_for_timeout(800)
    await page.evaluate("closeSheet()")
    page.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    await page.evaluate("openRestore()"); await page.fill('#restoreInput', payload)
    await page.click('.btn-row .btn-primary'); await page.wait_for_timeout(1200)
    check('restore round trip', (await page.evaluate("JSON.parse(localStorage.getItem('market_cal_2027_v3')).notes['2026-12-10']"))=='蕭家道買蔥兩把')
    check('restore keeps own font', await page.evaluate("JSON.parse(localStorage.getItem('market_cal_2027_v3')).fontSize")=='normal')
    old = {'tag':'叫貨行事歷備份','v':2,'data':{'order_helper_vendors_v2':'[]','order_helper_memories_v2':None,'order_history_v1':'[]','market_cal_2027_v3':json.dumps({'notes':{'2027-01-02':'蕭家道要蔥'},'customMarket':{},'customPork':{}})}}
    await page.evaluate("openRestore()"); await page.fill('#restoreInput', json.dumps(old, ensure_ascii=False))
    await page.click('.btn-row .btn-primary'); await page.wait_for_timeout(1200)
    check('old order-app backup restores calendar part', (await page.evaluate("JSON.parse(localStorage.getItem('market_cal_2027_v3')).notes"))=={'2027-01-02':'蕭家道要蔥'})
    check('android strip says 教我 (no prompt)', await page.is_visible('#installStrip') and '教我' in await page.inner_text('#installGo'))
    # voice not-allowed → keyboard mode
    await page.evaluate("""window.webkitSpeechRecognition=function(){const r=this;r.start=()=>setTimeout(()=>r.onerror&&r.onerror({error:'not-allowed'}),10);r.abort=()=>{};}""")
    await page.evaluate("openVoiceModal('home')"); await page.wait_for_timeout(200)
    check('not-allowed → keyboard mic mode', await page.evaluate("document.getElementById('vcTranscript').contentEditable")=='true' and '鍵盤' in await page.inner_text('#vcStatusText'))
    await page.evaluate("cancelVoiceModal()")
    check('no errors android', not errs); print(errs)
    await ctx.close()
    # LINE in-app
    ctx, page, errs = await newpage(b, IOS_LINE)
    await page.click('.big-choice:not(.elder)'); await page.wait_for_timeout(500)
    check('LINE guide says switch to Safari', await page.is_visible('text=先換到 Safari 打開'))
    await page.evaluate("closeSheet()")
    check('LINE strip shown', 'LINE' in await page.inner_text('#installText'))
    await page.screenshot(path=f'{OUT}/s6_line.png')
    await page.click('#installGo'); await page.wait_for_timeout(500)
    check('LINE → openExternalBrowser=1', 'openExternalBrowser=1' in page.url)
    check('no errors LINE', not errs); print(errs)
    await b.close()
asyncio.run(main()); srv.terminate()
print(sum(1 for r in R if r[0]=='PASS'),'/',len(R))
