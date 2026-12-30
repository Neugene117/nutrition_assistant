"""Browser test of the normal user's screen: questions plus the 3D body, nothing else."""
import sys, uuid
from pathlib import Path
from playwright.sync_api import expect, sync_playwright
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "e2e_shots"); OUT.mkdir(exist_ok=True, parents=True)
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport=dict(width=1366, height=768)); pg.set_default_timeout(20000)
    pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
    pg.goto("http://localhost:8000"); pg.get_by_role("button", name="Create an account").click()
    pg.get_by_label("Name").fill("Amina Test"); pg.get_by_label("Email").fill(f"e2e-{uuid.uuid4().hex[:8]}@test.org"); pg.get_by_label("Password").fill("strong-pass-1")
    pg.get_by_role("button", name="Create account").click()
    expect(pg.get_by_label("Your message")).to_be_visible(); pg.wait_for_timeout(5000)
    assert pg.get_by_role("navigation").count() == 0 and pg.get_by_text("Dashboard").count() == 0
    pg.screenshot(path=str(OUT / "s1_start.png"))
    pg.get_by_label("Your message").fill("What happens when the body does not receive enough vitamin A?"); pg.get_by_label("Send").click()
    expect(pg.get_by_text("night blindness")).to_be_visible(); expect(pg.get_by_role("button", name="Whole body")).to_be_visible(); pg.wait_for_timeout(2500); pg.screenshot(path=str(OUT / "s2_eyes.png"))
    pg.get_by_role("button", name="Whole body").click(); pg.wait_for_timeout(2500)
    box = pg.locator("canvas").bounding_box(); pg.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] * .36)
    expect(pg.get_by_text("Which nutrients are good for the").last).to_be_visible(); pg.wait_for_timeout(3000); pg.screenshot(path=str(OUT / "s3_click.png"))
    pg.goto("http://localhost:8000/planner"); expect(pg.get_by_label("Your message")).to_be_visible(); assert pg.get_by_text("Make my plan").count() == 0
    pg.set_viewport_size(dict(width=390, height=844)); pg.wait_for_timeout(4000); assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth"); pg.screenshot(path=str(OUT / "s4_phone.png"))
    pg.get_by_role("button", name="Log out").click(); expect(pg.get_by_role("heading", name="Log in")).to_be_visible(); b.close()
assert not errors, errors
print("simple screen: all checks passed")
