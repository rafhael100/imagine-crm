"""Render the two synthetic Blade outputs locally. No calls to the Dev sites."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

root = Path(os.environ['CRM_TEST_OUTPUT'])
logo = Path('public/assets/logo-imagine.png').read_bytes()
url = 'https://example.test/painel?section=automation'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    for width in [1440, 1024, 768, 390, 320]:
        for mode in ['preview', 'result']:
            page = browser.new_page(viewport={'width':width,'height':950},reduced_motion='reduce')
            page.set_default_timeout(2000)
            failures = []
            def offline(route):
                if route.request.url==url and route.request.method=='GET':
                    return route.fulfill(content_type='text/html',body=(root/(mode+'.html')).read_text())
                if route.request.url=='https://example.test/assets/logo-imagine.png':
                    return route.fulfill(content_type='image/png',body=logo)
                failures.append(route.request.url)
                route.abort()
            page.route('**/*',offline)
            page.goto(url)
            q=page.locator
            assert q('#jornadas').is_visible()
            assert q('#jornadas details').count()==5
            assert not q('#jornadas form:not(:has(input[name="_token"]))').count()
            assert not q('#jornadas form:not([method="post"])').count()
            assert not q('#jornadas form:not([action="/preferencias"])').count()
            assert not q('#jornadas form:not(:has(input[name="part"][value="journeys"]))').count()
            assert q('#jornadas form').count()>=3
            assert q('#jornadas details.card form').count()==0
            assert q('#jornadas input[name="consent"]').count()==(mode=='preview')
            if mode=='preview':
                consent=q('input[name="consent"]')
                consent.focus()
                page.keyboard.press('Space')
                assert consent.is_checked()
                page.keyboard.press('Tab')
                assert 'Confirmar ativação' in q(':focus').inner_text()
            else:
                assert 'LEAD_TESTE_NOVO estava sem contato' in q('#j-results').inner_text()
            page.evaluate("document.querySelector('#jornadas').scrollIntoView()")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (mode,width,page.evaluate("document.documentElement.scrollWidth"))
            if width in [1440,768,390]:
                page.screenshot(path=str(root/f'{width}-crm-{mode}.png'))
            if mode == 'result' and width in [1440,768,390]:
                page.evaluate("document.querySelector('#j-results').scrollIntoView()")
                page.screenshot(path=str(root/f'{width}-crm-history.png'))
            for item in q('#jornadas details > summary').all():
                item.focus()
                page.keyboard.press('Enter')
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(width,mode,item.inner_text())
            assert not failures, failures
            page.close()
        print('OK',width,'painel, simulação, aviso, teclado, formulários e layout')
    browser.close()
