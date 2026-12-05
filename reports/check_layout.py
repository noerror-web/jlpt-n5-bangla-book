from pathlib import Path
from playwright.sync_api import sync_playwright

url = 'file://' + str(Path(__file__).resolve().parent.joinpath('jlpt-n5-bangla.html'))
failures = []

with sync_playwright() as p:
    browser = p.chromium.launch()
    for w, h in ((390, 844), (1280, 900)):
        page = browser.new_page(viewport={'width': w, 'height': h})
        page.goto(url)
        page.wait_for_timeout(500)
        info = page.evaluate("""() => ({
            sw: document.documentElement.scrollWidth,
            iw: innerWidth,
            pages: document.querySelectorAll('section.page').length,
        })""")
        over = info['sw'] > info['iw'] + 1
        print(w, info, 'h-overflow:', over)
        if over:
            failures.append(f'{w}px: horizontal overflow')
        if info['pages'] < 90:
            failures.append(f'{w}px: only {info["pages"]} pages rendered')
        page.close()
    browser.close()

print('layout check:', 'FAIL ' + '; '.join(failures) if failures else 'OK')
raise SystemExit(1 if failures else 0)
