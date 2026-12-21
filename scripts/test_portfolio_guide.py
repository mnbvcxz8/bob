"""Run with Python Playwright and Chrome. Intercept all requests, including CopilotKit."""
import json
import mimetypes
from pathlib import Path
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def respond(route):
    request = route.request
    url = urlsplit(request.url)
    if url.hostname == "localhost":
        path = (ROOT / unquote(url.path.lstrip("/") or "index.html")).resolve()
        if ROOT in path.parents and path.is_file():
            return route.fulfill(path=path, content_type=mimetypes.guess_type(path.name)[0] or "application/octet-stream")
    if url.hostname != "ask.gistory.work":
        return route.abort()
    headers = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*",
               "Access-Control-Allow-Methods": "GET,POST,OPTIONS"}
    if request.method == "OPTIONS":
        return route.fulfill(headers=headers)
    if url.path.endswith("/info"):
        return route.fulfill(headers=headers, json={"version": "1.91.0", "agents": {"default": {"description": "test"}}})
    if not url.path.endswith("/run"):
        return route.abort()

    data = request.post_data_json
    messages = data["messages"]
    match = "<jd>" in messages[-1]["content"]
    if match:
        assert len(messages[-1]["content"]) >= 3000
    else:
        assert "<jd>" not in str(messages), "Raw JD leaked into a subsequent request"
    args = {"stops": [
        {"kind": "project", "ref": "16", "why": "Fleet orchestration"},
        {"kind": "career", "ref": "GLP Robotics", "why": "Engineering leadership"},
    ]} if match else {"number": 8}
    ids = {k: data[k] for k in ("threadId", "runId")}
    msg, tool = "m" + data["runId"], "t" + data["runId"]
    events = [
        dict(type="RUN_STARTED", **ids),
        dict(type="TEXT_MESSAGE_START", messageId=msg, role="assistant"),
        dict(type="TEXT_MESSAGE_CONTENT", messageId=msg, delta="Relevant experience."),
        dict(type="TEXT_MESSAGE_END", messageId=msg),
        dict(type="TOOL_CALL_START", toolCallId=tool, toolCallName="startTour" if match else "openProject"),
        dict(type="TOOL_CALL_ARGS", toolCallId=tool, delta=json.dumps(args)),
        dict(type="TOOL_CALL_END", toolCallId=tool),
        dict(type="RUN_FINISHED", **ids),
    ]
    route.fulfill(headers=headers, content_type="text/event-stream",
                  body="".join("data: " + json.dumps(e) + "\n\n" for e in events))


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 800},
                            is_mobile=width < 500, has_touch=width < 500,
                            reduced_motion="reduce" if width == 320 else "no-preference")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", respond)
    page.set_default_timeout(10000)
    page.add_init_script("""
      window.spoken = [];
      Object.defineProperty(window, 'speechSynthesis', {value: {
        speak: u => spoken.push(u.lang), pause: () => spoken.push('pause'),
        resume: () => spoken.push('resume'), cancel: () => spoken.push('cancel')
      }, configurable: true});
      window.SpeechRecognition = class {
        start() { this.onresult({results:[[{transcript:'Show me Tesla'}]]}); this.onend(); }
      };
    """)
    if width == 320:
        page.add_init_script("Object.defineProperty(window,'SpeechSynthesisUtterance',{value:undefined})")
    page.goto("http://localhost/", wait_until="domcontentloaded")
    if width == 390:
        page.click("#lang")
        page.wait_for_selector("html[lang^=zh]")
    page.click(".ask-mic")
    assert not page.locator(".ask-quick [data-guide=mic]").count()
    assert page.input_value("#ask-input") == "Show me Tesla"
    page.click("[data-guide=overview]")
    assert not page.evaluate("spoken.length"), "Narration must be off by default"
    if width != 320:
        page.click("[data-a=sound]")
    page.click("[data-a=next]")
    playing = "Array.from(document.querySelectorAll('video')).some(v => !v.paused && v.src.endsWith('01d.mp4'))"
    if width != 320:
        page.wait_for_function(playing)
    page.mouse.wheel(0, 80)
    page.wait_for_function("['Resume','继续'].includes(document.querySelector('[data-a=pause]').textContent)")
    assert not page.evaluate(playing)
    page.click("[data-a=pause]")
    if width != 320:
        page.wait_for_function(playing)
        assert page.evaluate("spoken.includes('resume')")
    else:
        assert not page.evaluate("spoken.length")
    page.keyboard.press("Escape")
    assert not page.locator(".tour").count()
    page.click("[data-guide=jd]")
    page.fill("#guide-role", "fleet " * 501)
    page.click("[value=match]")
    page.wait_for_selector(".tour.in")
    assert page.text_content(".tour-name").startswith("16")
    page.click("[data-a=next]")
    assert "GLP" in page.text_content(".tour-name") or "普洛斯" in page.text_content(".tour-name")
    page.keyboard.press("Escape")
    page.fill("#ask-input", "Show Shelr")
    page.press("#ask-input", "Enter")
    page.wait_for_selector(".guided .title:has-text('Shelr')" if width < 500 else "#ix-cap h3:has-text('Shelr')")
    page.wait_for_selector("[data-guide=overview]:enabled")
    page.clock.install()
    page.evaluate("scrollTo(0, 0)")
    page.wait_for_timeout(300)
    start = page.evaluate("scrollY")
    page.evaluate("document.querySelector('[data-guide=overview]').click()")
    for title in ["16", "02", "03", "07", "特斯拉" if width == 390 else "Tesla", "ATOM"]:
        assert page.text_content(".tour-name").startswith(title)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.clock.fast_forward(15000)
    assert not page.locator(".tour").count()
    page.wait_for_timeout(1500)
    # The fake clock can leave a page rAF mid-step; real-time runs land exactly on start.
    assert abs(page.evaluate("scrollY") - start) < 16, (width, start, page.evaluate("scrollY"))
    assert not errors, errors
    page.close()
    print("PASS", width)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        for viewport in (1440, 390, 320):
            check(browser, viewport)
        browser.close()
