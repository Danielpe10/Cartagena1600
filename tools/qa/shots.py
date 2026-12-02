"""Take the standard QA screenshots of the spectator view.

    python tools/qa/shots.py [http://127.0.0.1:5000] [out_dir]

Needs a running server (python play_server.py --spectate --no-browser) and Playwright with Chrome/Chromium.
Writes qa_*.png: the views the QA reviewer (studio/crew/qc.md) is given.  The views are fixed so that two
runs can be compared.  Each map has its own list; the script asks the server which map it is showing.
"""
import asyncio
import os
import sys

VIEWS = [          # name, simulation column, row, zoom
    ("all", 40, 24, 0.16),
    ("plaza", 39, 25, 0.62),
    ("town", 60, 34, 0.75),
    ("harbour", 9, 38, 0.75),
    ("farms", 22, 8, 0.6),
    ("barrio", 66, 12, 0.8),
    ("gate", 40, 44, 0.7),
    ("corner", 74, 42, 0.7),
    ("close", 44, 33, 1.4),
    ("palace", 36, 20, 1.3),
    ("inn", 30, 19, 1.3),
    ("south", 41, 53, 0.6),
    ("sea", -3, 38, 0.6),
    ("east", 82, 28, 0.6),
]

PLAN_VIEWS = {     # for a plan map (play_server.py --map <name>): name, column, row, zoom
    "cartagena_real": [
        ("all", 192, 225, 0.072),
        ("city", 115, 215, 0.15),
        ("getsemani", 258, 222, 0.22),
        ("plaza", 115, 291, 0.62),
        ("market", 152, 262, 0.62),
        ("bridge", 170, 261, 0.9),
        ("trinidad", 258, 226, 0.8),
        ("sandiego", 72, 92, 0.5),
        ("seawall", 50, 235, 0.6),
        ("bastion", 52, 336, 0.7),
        ("fort", 334, 64, 0.5),
        ("causeway", 272, 124, 0.5),
        ("bocagrande", 150, 395, 0.35),
        ("close", 120, 268, 1.4),
        ("edge", 8, 225, 0.5),
        ("santodomingo", 86, 300, 1.0),
        ("compania", 144, 328, 1.0),
        ("sanfrancisco", 232, 258, 1.0),
        ("convento", 62, 243, 1.0),
        ("castle", 332, 62, 0.8),
        ("wharf", 172, 288, 0.7),
        ("wharfclose", 170, 284, 1.2),
        ("country", 300, 90, 0.3),
        ("farmstead", 338, 156, 0.8),
    ],
}


async def main(base, out):
    from playwright.async_api import async_playwright
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox"]}
        if os.path.exists("/usr/bin/google-chrome"):
            kw["executable_path"] = "/usr/bin/google-chrome"
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        await pg.goto(base + "/spectate?speed=6&cam=0&panel=0&music=0")
        await pg.wait_for_timeout(8000)
        shown = await pg.evaluate("MAP.map || 'standard'")
        views = VIEWS if shown == "standard" else PLAN_VIEWS[shown]
        print("map:", shown)
        for name, c, r, z in views:
            await pg.evaluate("base.x=isoX(%s*VS,%s*VS); base.y=isoY(%s*VS,%s*VS); base.z=%s; "
                              "handsOnUntil=performance.now()+600000" % (c, r, c, r, z))
            await pg.wait_for_timeout(3500)
            await pg.screenshot(path=os.path.join(out, "qa_%s.png" % name))
        print("page errors:", errors or "none")
        await b.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000",
                     sys.argv[2] if len(sys.argv) > 2 else "qa_out"))
