"""Browser walkthrough of the running app (http://localhost:8000). Needs: pip install playwright && playwright install chromium
Usage: python tests/e2e_browser.py [screenshot folder]"""
import sys, uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

URL, OUT = "http://localhost:8000/lecturer", Path(sys.argv[1] if len(sys.argv) > 1 else "e2e_shots")
OUT.mkdir(exist_ok=True, parents=True)
errors, results = [], []

def check(name, ok):
    results.append((name, bool(ok))); print(("PASS " if ok else "FAIL ") + name, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport=dict(width=1366, height=820)); pg.set_default_timeout(20000)
    pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
    pg.on("console", lambda m: errors.append(m.text[:300]) if m.type == "error" and "status of 4" not in m.text else None)
    def shot(n, full=False):
        if pg.locator("[aria-live=polite] p.shadow-lg").count(): pg.wait_for_timeout(4400)  # let the message disappear
        pg.screenshot(path=str(OUT / f"{n}.png"), full_page=full)
    lit = lambda: pg.evaluate("""() => { const c=document.querySelector('canvas'); return !!c && c.width>100 }""")
    nav = lambda t: pg.get_by_role("navigation").get_by_role("link", name=t).click()

    pg.goto(URL); pg.wait_for_timeout(4000); shot("01_login")
    pg.get_by_role("button", name="Create an account").click()
    pg.get_by_label("Name").fill("Amina Test"); pg.get_by_label("Email").fill(f"e2e-{uuid.uuid4().hex[:8]}@test.org"); pg.get_by_label("Password").fill("strong-pass-1")
    pg.get_by_role("button", name="Create account").click()
    expect(pg.get_by_role("heading", name="Hello, Amina")).to_be_visible(); check("register and open dashboard", True)

    nav("Profile")
    pg.get_by_label("Sex (for nutrient requirements)").select_option("female"); pg.get_by_label("Age").fill("22"); pg.get_by_label("Height (cm)").fill("165"); pg.get_by_label("Weight (kg)").fill("60")
    pg.get_by_label("Goal").select_option("more_iron"); pg.get_by_role("button", name="Save profile").click()
    expect(pg.get_by_text("Profile saved")).to_be_visible(); check("save profile", pg.get_by_text("Mifflin-St Jeor").count()); shot("02_profile")

    nav("AI assistant")
    def say(t):
        n = pg.locator("details").count()
        pg.get_by_label("Your message").fill(t); pg.get_by_label("Send").click(); pg.wait_for_function(f"document.querySelectorAll('details').length>{n}")
        pg.wait_for_timeout(300); return pg.locator(".bg-leaflt p").last.inner_text()
    check("chat answers with USDA data", "105 kcal" in say("What nutrients are found in bananas?"))
    check("chat asks for the missing amount", "How much" in say("I ate 2 eggs and beans for lunch"))
    check("chat records the meal", "Recorded for lunch" in say("a cup"))
    pg.locator("details summary").last.click(); pg.wait_for_timeout(500); shot("03_assistant")

    nav("Dashboard"); expect(pg.get_by_role("heading", name="Meals eaten")).to_be_visible(); pg.wait_for_timeout(1200)
    check("dashboard shows the chat meal", pg.get_by_text("Kidney beans (boiled) 177 g").count()); shot("04_dashboard", True)

    nav("Food explorer"); pg.wait_for_timeout(3500); check("3D food canvas", lit()); shot("05_food")
    pg.get_by_label("Search foods").fill("bananna"); pg.wait_for_timeout(1200); check("misspelled search finds banana", pg.get_by_role("button", name="Banana 105 kcal").count())
    photo = Path(__file__).parent / "photos/n07747607_orange__orange.JPEG"
    pg.get_by_label("Choose a food photo").set_input_files(str(photo)); expect(pg.get_by_text("This looks like Orange")).to_be_visible(); check("photo recognised as orange", True)
    pg.get_by_text("This looks like Orange").scroll_into_view_if_needed(); shot("06_photo")

    nav("3D body"); pg.wait_for_timeout(6000); check("3D body canvas", lit()); shot("07_body")
    pg.get_by_role("button", name="Heart").click(); expect(pg.get_by_role("heading", name="Heart")).to_be_visible(); pg.wait_for_timeout(2500); shot("08_body_heart")
    pg.get_by_role("button", name="Muscles").first.click(); pg.wait_for_timeout(2500); shot("09_body_muscles")
    pg.get_by_role("button", name="Skeleton").click(); pg.wait_for_timeout(2500); shot("10_body_bones")
    pg.get_by_role("button", name="Organs").click(); pg.wait_for_timeout(2500)
    box = pg.locator("canvas").bounding_box()
    hit = None
    for fy in (.12, .16, .2, .3, .34, .38, .42):  # click down the middle of the body until a part answers
        pg.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] * fy); pg.wait_for_timeout(500)
        if not pg.get_by_role("heading", name="Choose a body part").count(): hit = pg.locator("h2").first.inner_text(); break
    check(f"clicking the 3D model selects a part ({hit})", hit)

    nav("Meal planner"); pg.get_by_role("button", name="Make my plan").click(); expect(pg.get_by_role("heading", name="Plan check")).to_be_visible(); check("plan generated", pg.get_by_role("button", name="I ate this").count() == 4)
    before = pg.locator("section.card ul").nth(1).inner_text(); pg.get_by_role("button", name="is not available").nth(3).click(); pg.wait_for_timeout(1500)
    pg.get_by_role("button", name="I ate this").first.click(); expect(pg.get_by_text("breakfast recorded as eaten")).to_be_visible(); check("confirming a planned meal", pg.get_by_text("Eaten", exact=True).count() == 1); pg.wait_for_timeout(600); shot("11_planner", True)

    pg.get_by_role("link", name="Send the robot").click(); pg.wait_for_timeout(5000); shot("12_robot_setup")
    pg.get_by_role("button", name="Start the robot").click(); pg.get_by_label("Fast").check(); pg.wait_for_timeout(6000); shot("13_robot_run")
    pg.get_by_label("Simulation step").focus(); pg.keyboard.press("End"); pg.wait_for_timeout(1500); check("robot finishes", pg.get_by_text("Finished: 5 of 5").count()); shot("14_robot_done")

    nav("Meal tracker"); pg.wait_for_timeout(1500); check("tracker lists chat and plan meals", pg.get_by_text("from the chat").count() and pg.get_by_text("from your plan").count()); shot("15_tracker", True)

    nav("AI lab"); pg.wait_for_timeout(500); shot("16_lab_map")
    for t, want in (("Search", "Both found the same best cost"), ("Forward chaining", "Explanation of the first conclusion"), ("Backward chaining", "Cross-check passed"), ("Knowledge and rules", "Rule base: 17 rules"), ("Planning", "the goal is reached"), ("Uncertainty", "Control strategy: what happens next")):
        pg.get_by_role("group", name="Algorithm").get_by_role("button", name=t, exact=True).click(); expect(pg.get_by_text(want).first).to_be_visible(); pg.wait_for_timeout(400); check(f"lab: {t}", True); shot("17_lab_" + t.split()[0].lower(), True)

    pg.set_viewport_size(dict(width=390, height=844))
    for path, n in (("/", "dash"), ("/foods", "foods"), ("/body", "body"), ("/assistant", "chat"), ("/planner", "plan"), ("/tracker", "track"), ("/robot", "robot"), ("/lab", "lab"), ("/profile", "profile")):
        pg.goto(URL + path); pg.wait_for_timeout(2500 if n not in ("body", "robot") else 5000)
        over = pg.evaluate("document.documentElement.scrollWidth - innerWidth"); check(f"mobile {n} fits the screen", over <= 0); shot("m_" + n)
    pg.get_by_label("Open menu").click(); pg.get_by_role("button", name="Log out").last.click(); expect(pg.get_by_role("heading", name="Log in")).to_be_visible(); check("log out", True)
    b.close()
check(f"no browser errors {errors[:5]}", not errors)
bad = [n for n, ok in results if not ok]
print(f"{len(results) - len(bad)}/{len(results)} checks passed"); sys.exit(bool(bad))
