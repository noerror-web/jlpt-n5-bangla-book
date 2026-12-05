"""Print reports/jlpt-n5-bangla.html to exports/jlpt-n5-bangla.pdf."""
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / 'reports' / 'jlpt-n5-bangla.html'
PDF = ROOT / 'exports' / 'jlpt-n5-bangla.pdf'

PDF.parent.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(HTML.as_uri(), wait_until='networkidle')
    page.wait_for_timeout(500)
    page.pdf(path=str(PDF), prefer_css_page_size=True, print_background=True)
    browser.close()

print(f'{PDF.relative_to(ROOT)}: {len(PdfReader(str(PDF)).pages)} pages')
