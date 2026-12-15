# Learning Journal – AI QA Test Runner

## Day 1 – 15 Dec 2026
- Set up Python virtual environment (venv) and fixed PowerShell execution policy
- Installed Playwright, openpyxl, Pillow, python-dotenv
- Built a runner that reads test cases from Excel and writes results back
- Added Full HD screen recording + embedded screenshots per test case
- Added video pacing (PAGE_PAUSE, SLOW_MO, END_HOLD)
- Smoke test: 3 Pass, 1 Blocked (OTP) – framework works end to end
- Generated 100 test cases for SauceDemo

## Mutation test – TC_082
- Changed expected tax from 2.40 to 2.50 on purpose → test correctly FAILED
- Proves the assertion really checks the value (not a fake pass)
- Restored with: git checkout -- test_steps.py
- Test structure: do the steps → read the screen → assert against expected → return actual

## Batch 5 – Menu & known issues (final)
- First full run: 98/100 – TC_091/TC_092 failed
- Investigated: live app added a new "Dynamic Catalog" submenu (Lazy Load, Spinner, Slider)
- Verified manually in browser, updated test cases to v1.1, kept assertions honest
- Lesson: a failing test is not always a bug – it can mean the requirement changed
- Lesson: verify file changes with a command, not assumption (Excel edit hadn't saved)
- Final: 100/100 pass