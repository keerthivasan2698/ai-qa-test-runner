"""
test_steps.py - Automated Playwright test steps for https://www.saucedemo.com.

One function per test case, named after the TC ID in lowercase (TC_001 -> tc_001),
with signature (page, env).
"""


class Blocked(Exception):
    """Raise when a test cannot be executed (OTP, CAPTCHA, no access...)."""


def login(page, env, user=None, password=None):
    """Navigate to QA_URL, fill username/password, and click Login."""
    page.goto(env["QA_URL"])
    page.fill('[data-test="username"]', env["QA_USERNAME"] if user is None else user)
    page.fill('[data-test="password"]', env["QA_PASSWORD"] if password is None else password)
    page.click('[data-test="login-button"]')


def assert_products_page(page, timeout=5000):
    """Verify navigation to /inventory.html with 'Products' title and 6 product cards."""
    page.wait_for_url("**/inventory.html", timeout=timeout)
    assert "/inventory.html" in page.url, f"Expected URL to contain '/inventory.html', got '{page.url}'"
    title_loc = page.locator('[data-test="title"]')
    title_loc.wait_for(state="visible", timeout=timeout)
    title = title_loc.inner_text().strip()
    assert title == "Products", f"Expected title 'Products', got '{title}'"
    card_count = page.locator('[data-test="inventory-item"]').count()
    assert card_count == 6, f"Expected 6 product cards, got {card_count}"
    return f"'Products' displayed at {page.url} with {card_count} product cards"


def assert_login_error(page, expected_msg):
    """Verify login error banner is visible and matches expected_msg."""
    err = page.locator('[data-test="error"]')
    assert err.is_visible(), f"Expected error message '{expected_msg}', but error banner is not visible"
    actual_msg = err.inner_text().strip()
    assert actual_msg == expected_msg, f"Expected error '{expected_msg}', got '{actual_msg}'"
    return err, actual_msg


# =============================================================================
# Batch 1: Login (TC_001 - TC_018)
# =============================================================================

def tc_001(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    return assert_products_page(page)


def tc_002(page, env):
    login(page, env, user="locked_out_user", password="secret_sauce")
    _, actual = assert_login_error(page, "Epic sadface: Sorry, this user has been locked out.")
    return f"Error shown: {actual}"


def tc_003(page, env):
    login(page, env, user="problem_user", password="secret_sauce")
    return assert_products_page(page)


def tc_004(page, env):
    login(page, env, user="performance_glitch_user", password="secret_sauce")
    return assert_products_page(page, timeout=15000)


def tc_005(page, env):
    login(page, env, user="error_user", password="secret_sauce")
    return assert_products_page(page)


def tc_006(page, env):
    login(page, env, user="visual_user", password="secret_sauce")
    return assert_products_page(page)


def tc_007(page, env):
    login(page, env, user="standard_user", password="wrong_sauce")
    _, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    return f"Error shown: {actual}"


def tc_008(page, env):
    login(page, env, user="unknown_user", password="secret_sauce")
    _, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    return f"Error shown: {actual}"


def tc_009(page, env):
    login(page, env, user="", password="secret_sauce")
    _, actual = assert_login_error(page, "Epic sadface: Username is required")
    return f"Error shown: {actual}"


def tc_010(page, env):
    login(page, env, user="standard_user", password="")
    _, actual = assert_login_error(page, "Epic sadface: Password is required")
    return f"Error shown: {actual}"


def tc_011(page, env):
    login(page, env, user="", password="")
    _, actual = assert_login_error(page, "Epic sadface: Username is required")
    return f"Error shown: {actual}"


def tc_012(page, env):
    login(page, env, user="   ", password="secret_sauce")
    _, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    return f"Error shown: {actual}"


def tc_013(page, env):
    login(page, env, user="Standard_user", password="secret_sauce")
    _, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    return f"Error shown: {actual}"


def tc_014(page, env):
    login(page, env, user="standard_user", password="Secret_sauce")
    _, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    return f"Error shown: {actual}"


def tc_015(page, env):
    login(page, env, user="SELECT name FROM sample", password="secret_sauce")
    _, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    return f"Error shown: {actual}"


def tc_016(page, env):
    login(page, env, user='<script type="text/plain">QA</script>', password="secret_sauce")
    err, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    script_count = err.locator("script").count()
    assert script_count == 0, f"Expected 0 <script> elements inside error container, got {script_count}"
    assert "<script" not in actual.lower(), f"Expected no script markup in error text, got '{actual}'"
    return f"Error shown without script element: {actual}"


def tc_017(page, env):
    login(page, env, user="a" * 1000, password="secret_sauce")
    _, actual = assert_login_error(
        page, "Epic sadface: Username and password do not match any user in this service"
    )
    return f"Error shown for 1000-char username: {actual}"


def tc_018(page, env):
    page.goto(env["QA_URL"])
    username_input = page.locator('[data-test="username"]')
    password_input = page.locator('[data-test="password"]')
    username_input.fill("standard_user")
    password_input.fill("secret_sauce")
    username_input.focus()

    pw_type = password_input.get_attribute("type")
    pw_len = len(password_input.input_value())
    user_type = username_input.get_attribute("type")
    user_val = username_input.input_value()

    assert pw_type == "password", f"Expected password input type='password', got '{pw_type}'"
    assert pw_len == 12, f"Expected password value length 12, got {pw_len}"
    assert user_type == "text", f"Expected username input type='text', got '{user_type}'"
    assert user_val == "standard_user", f"Expected username value 'standard_user', got '{user_val}'"
    return f"Password input has type='{pw_type}' with length {pw_len}; username reads '{user_val}'"
