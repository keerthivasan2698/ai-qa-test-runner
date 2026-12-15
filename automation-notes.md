# Automation Notes — Application vs. Expected Result Discrepancies

## TC_091 — Open and close the side menu
- **Expected:** The side menu panel opens with **4 links**, then closes, leaving Products visible at `/inventory.html`.
- **Actual:** The side menu panel opens with **5 links**: `['All Items', 'Dynamic Catalog', 'About', 'Logout', 'Reset App State']`.
- **Reasoning:** This is a genuine difference between the live SauceDemo application and the `testcases.xlsx` specification (category **(b)**). The live site now includes a fifth menu entry (`Dynamic Catalog`), whereas the test case expects 4 links. Per the honesty rules, the assertion in `tc_091` is left unchanged so the test accurately reports `Fail`.
- **Resolution:** App changed - verified manually on 15-Dec-2026, test case updated (v1.1)

## TC_092 — Check all menu entries and All Items
- **Expected:** Menu links are **All Items, About, Logout and Reset App State**; clicking All Items opens Products with 6 cards.
- **Actual:** Menu links are `['All Items', 'Dynamic Catalog', 'About', 'Logout', 'Reset App State']` (includes an extra `Dynamic Catalog` entry between `All Items` and `About`).
- **Reasoning:** Genuine application change vs. `testcases.xlsx` (category **(b)**). The live SauceDemo sidebar contains `Dynamic Catalog`, which is not listed in the expected result. Per the honesty rules, the assertion in `tc_092` is left unchanged so the test accurately reports `Fail` until the manual test sheet is updated if `Dynamic Catalog` is intended.
- **Resolution:** App changed - verified manually on 15-Dec-2026, test case updated (v1.1)
