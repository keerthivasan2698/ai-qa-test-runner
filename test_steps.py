"""
test_steps.py - one function per test case, named after the TC ID in lowercase
(TC_001 -> tc_001). Antigravity writes/extends this file from your sheet.

Rules for every function:
  - Signature: def tc_xxx(page, env)
  - env has QA_URL, QA_USERNAME, QA_PASSWORD (from .env)
  - Return a short "Actual Result" string when it passes
  - Use assert with a clear message for the expected result -> becomes "Fail"
  - raise Blocked("exact reason") when it cannot be tested -> becomes "Blocked"

Example below targets https://www.saucedemo.com (public demo site).
"""


class Blocked(Exception):
    """Raise when a test cannot be executed (OTP, CAPTCHA, no access...)."""


def login(page, env, user=None, password=None):
    page.goto(env["QA_URL"])
    page.fill("#user-name", env["QA_USERNAME"] if user is None else user)
    page.fill("#password", env["QA_PASSWORD"] if password is None else password)
    page.click("#login-button")


# TC_001 - Positive: valid login
def tc_001(page, env):
    login(page, env)
    title = page.locator(".title").inner_text()
    assert title == "Products", f"Expected 'Products' page, got '{title}'"
    return "Logged in successfully, Products page displayed"


# TC_002 - Negative: wrong password
def tc_002(page, env):
    login(page, env, password="wrong_pass_123")
    err = page.locator("[data-test='error']")
    assert err.is_visible(), "No error message shown for wrong password"
    return f"Error shown: {err.inner_text()}"


# TC_003 - Edge: empty username and password
def tc_003(page, env):
    login(page, env, user="", password="")
    err = page.locator("[data-test='error']")
    assert err.is_visible(), "No validation error for empty credentials"
    assert "Username is required" in err.inner_text(), f"Wrong message: {err.inner_text()}"
    return f"Validation shown: {err.inner_text()}"


# TC_004 - Example of a case the automation cannot do
def tc_004(page, env):
    raise Blocked("Requires OTP sent to registered mobile - no access in QA environment")
