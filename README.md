# AI-QA Test Runner

**Excel test cases in → Playwright automation → Excel report with embedded screenshots and Full HD screen recordings out.**

100 manual test cases for [SauceDemo](https://www.saucedemo.com), automated end to end with Python + Playwright using an AI coding agent, reviewed batch by batch by a QA engineer.

![Python](https://img.shields.io/badge/Python-3.14-blue) ![Playwright](https://img.shields.io/badge/Playwright-Python-2EAD33) ![Tests](https://img.shields.io/badge/tests-100%2F100%20pass-brightgreen) ![AI-assisted](https://img.shields.io/badge/AI--assisted-human%20reviewed-purple)

---

## Demo: end-to-end order (TC_087)

[TC_087_end_to_end_order.webm](https://github.com/user-attachments/assets/0c8d4c28-178f-4ee0-8469-3548a555838c)


*Login → add to cart → checkout → overview → "Thank you for your order!" Recorded automatically by the runner in 1920×1080.*

---

## What it does

```
testcases.xlsx      →   test_steps.py      →   run_tests.py       →   test-report.xlsx
(WHAT to test)          (HOW to test,          (engine: runs each      + screenshot embedded per row
 100 manual cases)       one function per       test in a fresh         + Full HD video link per row
                         test case)             browser, records)      + colour-coded status + summary
```

- **Test cases stay in Excel.** Manual testers keep working in the format they know.
- **Every test produces evidence.** A screenshot is embedded inside its row of the report, and a Full HD recording is linked next to it.
- **Honest statuses.** Pass / Fail / Blocked / Not Executed, with the exact reason in Remarks.
- **Video-friendly pacing.** Configurable pause on every page load, slowed actions and a final hold, so recordings are easy to follow.

## Results

| Module | Test cases | Result |
|---|---|---|
| Login | 18 | ✅ 18/18 |
| Products page | 16 | ✅ 16/16 |
| Product details | 8 | ✅ 8/8 |
| Cart | 18 | ✅ 18/18 |
| Checkout information | 18 | ✅ 18/18 |
| Checkout overview & complete | 12 | ✅ 12/12 |
| Menu & logout | 6 | ✅ 6/6 |
| Known-issue reproductions | 4 | ✅ 4/4 |
| **Total** | **100** | **✅ 100/100** |

Mix: **40 positive · 35 negative · 25 edge**. Full report: [`showcase/test-report-100-pass.xlsx`](showcase/test-report-100-pass.xlsx)

## What I learned along the way

**1. Most UI test failures are synchronization, not bugs.**
On first runs, 23 tests failed (9 in Products, 14 in Cart). Every one was the script reading the page before React finished rendering. For example, the URL changed to `/cart.html` while the title still said "Products". The fix was explicit waits for an element unique to the destination page, never fixed sleeps. Screenshot evidence confirmed each case before it was classed as a script issue.

**2. A test that can't fail is worthless, so I checked.**
Mutation test: I changed TC_082's expected tax from `$2.40` to `$2.50`, and the test correctly failed. Then I restored it with `git checkout`.

**3. A failing test isn't always a bug. Sometimes the requirement changed.**
The first full run was 98/100. TC_091 and TC_092 failed because the live site had added a new **"Dynamic Catalog"** submenu (Lazy Load, Spinner, Slider) that the test cases didn't know about. I verified it manually in the browser, updated the test cases to v1.1 and kept the assertions strict. The full trail is in the commit history and [`automation-notes.md`](automation-notes.md).

## How the AI agent was used (and kept honest)

The automation code was written by an AI coding agent (Google Antigravity) working in 5 batches. I designed the test cases, ran every batch myself and reviewed the results. Rules the agent had to follow:

- Never modify the runner, the test cases, or credentials.
- Script problem (selector, timing) → fix it. **Application behaves differently → never change the assertion; log it in `automation-notes.md`.**
- After every fix: `git diff test_steps.py | Select-String "^-.*assert"` must be empty, so no assertion was removed to force a pass.

Each batch has its own commit, so the whole process is visible in the history.

## Project structure

```
├── run_tests.py          # runner: Excel in → Playwright → Excel report, screenshots, videos
├── test_steps.py         # one function per test case (tc_001 … tc_100) + reusable helpers
├── testcases.xlsx        # 100 manual test cases (v1.1)
├── automation-notes.md   # app-vs-test-case discrepancies and their resolution
├── LEARNING.md           # day-by-day learning journal
├── showcase/             # demo video + final 100/100 report
├── requirements.txt
└── .env.example          # QA_URL, QA_USERNAME, QA_PASSWORD (real .env is git-ignored)
```

## Run it yourself

```bash
python -m venv venv
venv\Scripts\activate            # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
playwright install chromium
copy .env.example .env           # macOS/Linux: cp .env.example .env

python run_tests.py testcases.xlsx
```

Speed and recording options (environment variables):

| Variable | Default | Meaning |
|---|---|---|
| `HEADED` | `0` | `1` to watch the browser |
| `PAGE_PAUSE` | `3` | seconds to hold after each page load |
| `SLOW_MO` | `400` | ms between actions |
| `END_HOLD` | `2` | seconds to hold the final screen |

Fast run: `PAGE_PAUSE=0 SLOW_MO=0 END_HOLD=0` (all 100 tests in a few minutes).

## Tech stack

Python · Playwright · openpyxl · Pillow · python-dotenv · Git/GitHub · Google Antigravity (AI agent) · VS Code

---

**Keerthivasan G**, QA Engineer (5.5 years: healthcare, banking, automotive) · Manual + Automation · Playwright · API (Postman) · Performance (JMeter)
[LinkedIn](https://www.linkedin.com/in/keerthivasan-giri-3aa7491b2/) · [GitHub](https://github.com/keerthivasan2698)
