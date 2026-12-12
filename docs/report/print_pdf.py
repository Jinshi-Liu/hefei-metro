"""用 Playwright / Chromium 截取离线页面并打印项目报告。"""
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    tab = browser.new_page(viewport={"width":1390,"height":1600}, device_scale_factor=1.6, offline=True)
    tab.goto((HERE.parents[1]/"results"/"flow_map.html").as_uri())
    tab.locator('[data-metric="loss"]').click()
    tab.locator("#slider").fill("2")
    assert tab.locator("#clock").inner_text() == "08:00"
    tab.screenshot(path=HERE/"figures"/"flow.png",clip={"x":15,"y":13,"width":1360,"height":1110})
    tab.goto((HERE/"print.html").as_uri())
    tab.emulate_media(media="print")
    tab.evaluate("document.fonts.ready")
    assert tab.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
    # 只对长页微调字号和段落间距。超过可打印区域就停止，避免截断正文。
    sizes = tab.evaluate("""() => Array.from(document.querySelectorAll("article"), a=>{
      const bottom = ()=>a.getBoundingClientRect().bottom;
      const limit = a.parentNode.querySelector('footer').getBoundingClientRect().top-14;
      let s=1;
      while(bottom()>limit && s>.85){
        s-=.01; a.style.setProperty('--scale',s);
      }
      return [a.parentNode.id,Math.round(s*100),Math.round(limit-bottom())];
    })""")
    print("page, type scale %, space left (px):", sizes)
    if any(gap<0 for _,_,gap in sizes):
        raise RuntimeError("页面超出可打印区域，请缩小插图或调整段落")
    tab.pdf(path=HERE/"项目报告.pdf", print_background=True, prefer_css_page_size=True,
            outline=True, tagged=True)
    browser.close()
