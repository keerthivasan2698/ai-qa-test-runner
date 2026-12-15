"""
run_tests.py - Runs test cases from your Excel sheet with Playwright,
embeds a screenshot INSIDE each row and links that row's screen recording.

Usage:
    python run_tests.py testcases.xlsx

One-time setup:
    pip install playwright openpyxl pillow python-dotenv
    playwright install chromium

Folder layout:
    testcases.xlsx      <- your sheet (row 1 = headers, must have a "TC ID" column)
    test_steps.py       <- one function per test case (Antigravity writes this)
    .env                <- QA_URL, QA_USERNAME, QA_PASSWORD
    run_tests.py        <- this file (do not let the AI change it)

Output (your original sheet is never overwritten):
    test-report.xlsx    <- your sheet + Actual Result, Status, Screenshots,
                           Screen Recording, Remarks + a Summary sheet
    screenshots/TC_xxx.png
    videos/TC_xxx.webm
"""
import os
import sys
import shutil
import datetime
import traceback
from pathlib import Path

from dotenv import load_dotenv
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter
from PIL import Image as PILImage
from playwright.sync_api import sync_playwright

import test_steps

# ---------- settings ----------
OUTPUT_FILE = "test-report.xlsx"
SHOT_DIR = Path("screenshots")
VIDEO_DIR = Path("videos")
THUMB_WIDTH_PX = 260                      # screenshot size inside the cell
VIEWPORT = {"width": 1920, "height": 1080}   # Full HD recording + screenshots
HEADED = os.getenv("HEADED", "0") == "1"  # set HEADED=1 to watch the browser

OUTPUT_COLUMNS = ["Actual Result", "Status", "Screenshots", "Screen Recording", "Remarks"]
STATUS_COLORS = {
    "Pass": "C6EFCE",
    "Fail": "FFC7CE",
    "Blocked": "FFEB9C",
    "Not Executed": "D9D9D9",
}


def header_map(ws):
    """Return {lowercase header name: column index} from row 1."""
    return {
        str(c.value).strip().lower(): c.column
        for c in ws[1]
        if c.value is not None
    }


def ensure_output_columns(ws):
    cols = header_map(ws)
    next_col = ws.max_column + 1
    for name in OUTPUT_COLUMNS:
        if name.lower() not in cols:
            cell = ws.cell(row=1, column=next_col, value=name)
            cell.font = Font(bold=True)
            cols[name.lower()] = next_col
            next_col += 1
    return cols


def embed_screenshot(ws, img_path, row, col):
    """Place a thumbnail of the screenshot inside the cell and size the row to fit."""
    with PILImage.open(img_path) as im:
        w, h = im.size
    scale = THUMB_WIDTH_PX / w
    pic = XLImage(str(img_path))
    pic.width, pic.height = int(w * scale), int(h * scale)
    cell_ref = f"{get_column_letter(col)}{row}"
    ws.add_image(pic, cell_ref)
    # Excel row height is in points (1 px ~ 0.75 pt)
    ws.row_dimensions[row].height = max(ws.row_dimensions[row].height or 15, pic.height * 0.75 + 6)
    ws.column_dimensions[get_column_letter(col)].width = THUMB_WIDTH_PX / 7 + 2
    # Clicking the cell also opens the full-size image
    ws.cell(row=row, column=col).hyperlink = str(img_path).replace("\\", "/")


def link_video(ws, video_path, row, col, tc_id):
    cell = ws.cell(row=row, column=col, value=f"▶ Play {tc_id}")
    cell.hyperlink = str(video_path).replace("\\", "/")
    cell.font = Font(color="0563C1", underline="single")
    ws.column_dimensions[get_column_letter(col)].width = 18


def run_one(browser, tc_id, env):
    """Run a single test case. Returns (status, actual, remarks, screenshot, video)."""
    func = getattr(test_steps, tc_id.strip().lower().replace("-", "_"), None)
    if func is None:
        return "Not Executed", "", "No automated steps written for this test case", None, None

    tmp_video = VIDEO_DIR / "_tmp"
    context = browser.new_context(
        viewport=VIEWPORT,
        record_video_dir=str(tmp_video),
        record_video_size=VIEWPORT,
    )
    page = context.new_page()
    status, actual, remarks = "Pass", "", ""
    try:
        actual = func(page, env) or "Completed as expected"
    except AssertionError as e:
        status, actual = "Fail", str(e) or "Assertion failed"
        remarks = "Expected result not met - verify manually and log bug"
    except Exception as e:
        if e.__class__.__name__ == "Blocked":
            status, actual, remarks = "Blocked", "", str(e)
        else:
            status = "Fail"
            actual = f"{e.__class__.__name__}: {str(e).splitlines()[0] if str(e) else ''}"
            remarks = "Script or application error - verify manually before logging a bug"
            traceback.print_exc()

    shot = SHOT_DIR / f"{tc_id}.png"
    try:
        page.screenshot(path=str(shot))
    except Exception:
        shot = None

    video_src = page.video.path() if page.video else None
    context.close()  # video file is finalized on close
    video = None
    if video_src and Path(video_src).exists():
        video = VIDEO_DIR / f"{tc_id}.webm"
        shutil.move(video_src, video)
    return status, actual, remarks, shot, video


def write_summary(wb, results, env_url):
    if "Summary" in wb.sheetnames:
        del wb["Summary"]
    ws = wb.create_sheet("Summary", 0)
    total = len(results)
    counts = {s: sum(1 for r in results if r == s) for s in STATUS_COLORS}
    executed = counts["Pass"] + counts["Fail"]
    rows = [
        ("Execution date", datetime.datetime.now().strftime("%d-%b-%Y %H:%M")),
        ("Environment", env_url),
        ("Total test cases", total),
        ("Passed", counts["Pass"]),
        ("Failed", counts["Fail"]),
        ("Blocked", counts["Blocked"]),
        ("Not Executed", counts["Not Executed"]),
        ("Pass % (of executed)", f"{(counts['Pass'] / executed * 100):.1f}%" if executed else "0%"),
        ("Note", "AI-assisted execution. All Fail results manually verified before sign-off."),
    ]
    for r, (k, v) in enumerate(rows, start=1):
        ws.cell(row=r, column=1, value=k).font = Font(bold=True)
        ws.cell(row=r, column=2, value=v)
        if k in STATUS_COLORS:
            ws.cell(row=r, column=2).fill = PatternFill("solid", fgColor=STATUS_COLORS[k])
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 70


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python run_tests.py testcases.xlsx")
    load_dotenv()
    env = {k: os.getenv(k, "") for k in ("QA_URL", "QA_USERNAME", "QA_PASSWORD")}
    if not env["QA_URL"]:
        sys.exit("QA_URL missing in .env")

    SHOT_DIR.mkdir(exist_ok=True)
    VIDEO_DIR.mkdir(exist_ok=True)

    wb = load_workbook(sys.argv[1])
    ws = wb.worksheets[0]
    cols = ensure_output_columns(ws)
    if "tc id" not in cols:
        sys.exit('Row 1 must have a "TC ID" column')

    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not HEADED)
        for row in range(2, ws.max_row + 1):
            tc_id = ws.cell(row=row, column=cols["tc id"]).value
            if not tc_id:
                continue
            tc_id = str(tc_id).strip()
            print(f"Running {tc_id} ...", end=" ", flush=True)
            status, actual, remarks, shot, video = run_one(browser, tc_id, env)
            print(status)
            results.append(status)

            wrap = Alignment(wrap_text=True, vertical="top")
            ws.cell(row=row, column=cols["actual result"], value=actual).alignment = wrap
            st = ws.cell(row=row, column=cols["status"], value=status)
            st.fill = PatternFill("solid", fgColor=STATUS_COLORS[status])
            st.font = Font(bold=True)
            ws.cell(row=row, column=cols["remarks"], value=remarks).alignment = wrap
            if shot:
                embed_screenshot(ws, shot, row, cols["screenshots"])
            if video:
                link_video(ws, video, row, cols["screen recording"], tc_id)
        browser.close()

    shutil.rmtree(VIDEO_DIR / "_tmp", ignore_errors=True)
    write_summary(wb, results, env["QA_URL"])
    wb.save(OUTPUT_FILE)
    print(f"\nDone. Report: {OUTPUT_FILE}  (keep it together with screenshots/ and videos/)")


if __name__ == "__main__":
    main()
