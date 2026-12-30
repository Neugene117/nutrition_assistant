"""Browser test of the normal user's screen: greeting, answers with the 3D body, voice tour, saved conversations.
Usage: python tests/e2e_simple.py [screenshot folder]
Settings: APP_URL (another address), E2E_CHANNEL=chrome (use the installed Chrome)"""
import os, sys, uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

URL, OUT = os.environ.get("APP_URL", "http://localhost:8000"), Path(sys.argv[1] if len(sys.argv) > 1 else "e2e_shots")
OUT.mkdir(exist_ok=True, parents=True)
errors, results = [], []

def check(name, ok):
    results.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(channel=os.environ.get("E2E_CHANNEL"))
    pg = b.new_page(viewport=dict(width=1366, height=768)); pg.set_default_timeout(60000); expect.set_options(timeout=60000)
    pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
    shot = lambda n: pg.screenshot(path=str(OUT / f"{n}.png"))
    body, chats = pg.locator(".body3d"), pg.get_by_role("navigation", name="Conversations")
    parts = lambda: set(body.get_attribute("data-parts").split())
    step = lambda: int(body.get_attribute("data-step"))

    def ask(text):
        n = pg.locator("article").count()
        pg.get_by_label("Your message").fill(text); pg.get_by_label("Send").click(); pg.locator("article").nth(n).wait_for()
        return pg.locator("article").nth(n).inner_text()

    pg.goto(URL); pg.get_by_role("button", name="Create an account").click()
    pg.get_by_label("Name").fill("Amina Test"); pg.get_by_label("Email").fill(f"e2e-{uuid.uuid4().hex[:8]}@test.org"); pg.get_by_label("Password").fill("strong-pass-1")
    pg.get_by_role("button", name="Create account").click(); expect(pg.get_by_label("Your message")).to_be_visible(); pg.wait_for_timeout(3000)
    check("start shows only a greeting", pg.get_by_text("Hello Amina").count() == 1 and pg.locator("article").count() == 0 and parts() == set())
    check("no buttons on the 3D body and no lecturer pages", body.get_by_role("button").count() == 0 and pg.get_by_text("Dashboard").count() == 0); shot("s1_start")

    a = ask("What do carrots do in the body?"); check("carrot answer", "beta-carotene" in a.lower() and "Possible harm" in a)
    check("the 3D body shows the parts by itself", {"eyes", "skin", "liver"} <= parts() and body.get_by_role("button").count() == 0)
    check("asks before explaining", "Would you like me to explain" in pg.locator("article").last.inner_text() and step() == -1)
    pg.wait_for_timeout(4000); shot("s2_carrot")
    pg.get_by_role("button", name="Yes, explain").click(); expect(body.get_by_role("button", name="Pause")).to_be_visible(); check("explanation starts after yes", step() == 0)
    body.get_by_role("button", name="Next part").click(); expect(body.get_by_text("Supports: eyes")).to_be_visible(); check("explanation moves to the eyes", step() == 1); pg.wait_for_timeout(3000); shot("s3_tour")
    body.get_by_role("button", name="Pause").click(); expect(body.get_by_role("button", name="Continue")).to_be_visible()
    body.get_by_role("button", name="Stop explanation").click(); expect(body.get_by_role("button", name="Pause")).to_have_count(0); check("pause and stop", step() == -1)

    pg.get_by_role("button", name="Create new").click(); expect(pg.get_by_text("Hello Amina")).to_be_visible()
    check("Create new keeps the earlier conversation", chats.get_by_text("What do carrots do").count() == 1 and parts() == set())
    a = ask("How do calcium and protein support my bones and muscles?"); check("bones and muscles together", parts() == {"bones", "muscles"} and "Calcium" in a and "Protein" in a)
    pg.wait_for_timeout(5000); shot("s4_bones_muscles")
    a = ask("Energy 360/2000 kcal, protein 16.8/50 g, carbs 46/275 g, fat 11.1/78 g, fiber 0.6/28 g. Which nutrients give energy?"); check("nutrition label explained", "18%" in a)

    chats.get_by_role("button", name="What do carrots do", exact=False).first.click(); expect(pg.locator("article").first).to_contain_text("carrot"); pg.wait_for_function("document.querySelector('.body3d').dataset.parts.includes('eyes')")
    check("earlier conversation opens with its 3D view", True)
    check("and can be continued", "potassium" in ask("How much potassium do they have?").lower())
    pg.reload(); expect(chats.get_by_text("What do carrots do")).to_be_visible(); check("conversations are saved", chats.locator("li").count() == 2)
    row = chats.locator("li").last; row.hover(); row.get_by_role("button", name="Delete").click(); chats.get_by_role("button", name="Yes, delete").click(); expect(chats.locator("li")).to_have_count(1); check("delete a conversation", True)

    pg.goto(URL + "/planner"); expect(pg.get_by_label("Your message")).to_be_visible(); check("no planner for normal users", pg.get_by_text("Make my plan").count() == 0)
    pg.set_viewport_size(dict(width=390, height=844)); pg.wait_for_timeout(2500); check("fits a phone", pg.evaluate("document.documentElement.scrollWidth <= innerWidth")); shot("s5_phone")
    pg.get_by_label("Open conversations").click(); pg.get_by_role("button", name="Log out").last.click(); expect(pg.get_by_role("heading", name="Log in")).to_be_visible(); check("log out", True); b.close()
check(f"no browser errors {errors[:5]}", not errors)
print(f"{sum(results)}/{len(results)} checks passed"); sys.exit(not all(results))
