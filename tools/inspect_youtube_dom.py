from pathlib import Path
import sys

from cloakbrowser import launch_persistent_context

ctx = launch_persistent_context(Path(".browser-profile-inspect"), headless=True, locale="vi-VN", viewport={"width": 1440, "height": 1000})
try:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    video_id = sys.argv[1] if len(sys.argv) > 1 else "J550D0xAVK8"
    page.goto(f"https://www.youtube.com/watch?v={video_id}", wait_until="domcontentloaded")
    page.locator("ytd-comments#comments").scroll_into_view_if_needed()
    page.wait_for_timeout(8000)
    selectors = ["ytd-comments", "ytd-comment-thread-renderer", "ytd-comment-view-model", "ytd-comment-renderer", "#content-text", "a[href*='lc=']", "#published-time-text a"]
    for selector in selectors:
        print(selector, page.locator(selector).count())
    for selector in ("ytd-comment-replies-renderer", "ytd-comment-replies-renderer #more-replies", "ytd-comment-replies-renderer #button", "button[aria-label]"):
        nodes = page.locator(selector)
        print("BUTTON_SELECTOR", selector, nodes.count())
        for i in range(min(nodes.count(), 30)):
            node = nodes.nth(i)
            print("BUTTON", selector, i, node.get_attribute("aria-label"), node.inner_text()[:120])
    more = page.locator("ytd-comment-replies-renderer #more-replies-sub-thread button")
    scoped_more = page.locator("ytd-comments#comments ytd-comment-replies-renderer #more-replies-sub-thread button")
    print("REPLY_VISIBILITY", more.count(), [more.nth(i).is_visible() for i in range(more.count())], scoped_more.count(), [scoped_more.nth(i).is_visible() for i in range(scoped_more.count())])
    print("VISIBLE_REPLY_TEXT", page.locator("ytd-comments#comments").evaluate("""root => [...root.querySelectorAll('*')].filter(e => /\\d+ phản hồi/i.test((e.textContent||'').trim()) && (e.offsetWidth||e.offsetHeight)).slice(-30).map(e => ({tag:e.tagName,id:e.id,cls:e.className?.toString().slice(0,80),text:(e.textContent||'').trim().slice(0,80)}))"""))
    if more.count():
        target = next(scoped_more.nth(i) for i in range(scoped_more.count()) if scoped_more.nth(i).is_visible())
        target.click(force=True)
        page.wait_for_timeout(8000)
        print("AFTER_REPLY_CLICK", page.locator("ytd-comment-thread-renderer").first.locator("ytd-comment-view-model").count(), page.locator("ytd-comment-view-model").count())
        print("CLASSIFY", page.locator("ytd-comment-thread-renderer").evaluate_all("els => {const roots=els.filter(r=>!r.closest('ytd-comment-replies-renderer')); const rows=roots.flatMap(r=>[...r.querySelectorAll('ytd-comment-view-model')].map((x,i)=>i)); return {roots:roots.length,total:rows.length,replies:rows.filter(i=>i>0).length}}"))
        print("REPLY_RENDERER_STATE", target.locator("xpath=ancestor::ytd-comment-replies-renderer").evaluate("e => ({text:e.innerText,tags:[...e.querySelectorAll('*')].map(x=>x.tagName).filter((x,i,a)=>a.indexOf(x)===i)})"))
    print("SCROLL", page.evaluate("({y:scrollY,h:document.documentElement.scrollHeight})"))
    print("TEXT", page.locator("ytd-comments#comments").inner_text()[:3000])
    for selector in ("ytd-comment-thread-renderer", "ytd-comment-view-model", "ytd-comment-renderer"):
        if page.locator(selector).count():
            print("HTML", selector, page.locator(selector).first.evaluate("e => e.outerHTML")[:8000])
finally:
    ctx.close()
