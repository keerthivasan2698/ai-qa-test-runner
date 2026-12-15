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


def wait_for_inventory(page, timeout=5000):
    """Wait until /inventory.html and its product cards are rendered."""
    page.wait_for_url("**/inventory.html", timeout=timeout)
    page.locator('[data-test="product-sort-container"]').wait_for(state="visible", timeout=timeout)
    page.locator('[data-test="inventory-item"]').first.wait_for(state="visible", timeout=timeout)


def assert_products_page(page, timeout=5000):
    """Verify navigation to /inventory.html with 'Products' title and 6 product cards."""
    wait_for_inventory(page, timeout=timeout)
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
    err.wait_for(state="visible", timeout=5000)
    assert err.is_visible(), f"Expected error message '{expected_msg}', but error banner is not visible"
    actual_msg = err.inner_text().strip()
    assert actual_msg == expected_msg, f"Expected error '{expected_msg}', got '{actual_msg}'"
    return err, actual_msg


def parse_price(price_text):
    """Parse a currency string like '$29.99' into a float rounded to 2 decimals."""
    return round(float(price_text.strip().lstrip("$")), 2)


def select_sort(page, label):
    """Select an option by visible label in the inventory sort dropdown."""
    wait_for_inventory(page)
    page.locator('[data-test="product-sort-container"]').select_option(label=label)


def product_card(page, name):
    """Locate the inventory card whose product name matches exactly."""
    return page.locator('[data-test="inventory-item"]').filter(
        has=page.locator('[data-test="inventory-item-name"]', has_text=name)
    )


def get_inventory_items(page):
    """Return ordered list of dicts for all product cards on the inventory page."""
    wait_for_inventory(page)
    cards = page.locator('[data-test="inventory-item"]')
    items = []
    for i in range(cards.count()):
        card = cards.nth(i)
        price_text = card.locator('[data-test="inventory-item-price"]').inner_text().strip()
        items.append({
            "name": card.locator('[data-test="inventory-item-name"]').inner_text().strip(),
            "price_text": price_text,
            "price": parse_price(price_text),
            "desc": card.locator('[data-test="inventory-item-desc"]').inner_text().strip(),
            "button_text": card.locator("button").inner_text().strip(),
        })
    return items


def add_to_cart(page, name):
    """Click 'Add to cart' on the named product card on the inventory page."""
    wait_for_inventory(page)
    btn = product_card(page, name).locator("button")
    btn_text = btn.inner_text().strip()
    assert btn_text == "Add to cart", f"Expected 'Add to cart' button for '{name}', got '{btn_text}'"
    btn.click()


def open_product(page, name):
    """Open a product's detail page by clicking its name on the inventory page."""
    wait_for_inventory(page)
    product_card(page, name).locator('[data-test="inventory-item-name"]').click()
    page.locator('[data-test="back-to-products"]').wait_for(state="visible")


def get_cart_badge(page):
    """Return the integer cart badge count, or 0 if the badge is absent."""
    badge = page.locator('[data-test="shopping-cart-badge"]')
    if badge.count() == 0:
        return 0
    return int(badge.inner_text().strip())


def open_cart(page):
    """Navigate to Your Cart via the header shopping cart icon."""
    page.locator('[data-test="shopping-cart-link"]').click()
    page.wait_for_url("**/cart.html")
    page.locator('[data-test="checkout"]').wait_for(state="visible")
    title = page.locator('[data-test="title"]').inner_text().strip()
    assert title == "Your Cart", f"Expected 'Your Cart' page title, got '{title}'"


def read_cart_items(page):
    """Return ordered list of dicts for items currently listed in the cart."""
    rows = page.locator('[data-test="inventory-item"]')
    items = []
    for i in range(rows.count()):
        row = rows.nth(i)
        price_text = row.locator('[data-test="inventory-item-price"]').inner_text().strip()
        items.append({
            "name": row.locator('[data-test="inventory-item-name"]').inner_text().strip(),
            "price_text": price_text,
            "price": parse_price(price_text),
            "qty": int(row.locator('[data-test="item-quantity"]').inner_text().strip()),
        })
    return items


def assert_product_detail(page, expected_id, expected_name, expected_price):
    """Verify URL, product name, and price on a product detail page."""
    expected_path = f"/inventory-item.html?id={expected_id}"
    page.wait_for_url(f"**{expected_path}")
    page.locator('[data-test="back-to-products"]').wait_for(state="visible")
    assert expected_path in page.url, f"Expected URL containing '{expected_path}', got '{page.url}'"
    name = page.locator('[data-test="inventory-item-name"]').inner_text().strip()
    price_text = page.locator('[data-test="inventory-item-price"]').inner_text().strip()
    price = parse_price(price_text)
    assert name == expected_name, f"Expected product name '{expected_name}', got '{name}'"
    assert price == round(expected_price, 2), (
        f"Expected price ${expected_price:.2f}, got {price_text}"
    )
    return name, price_text


def remove_from_inventory(page, name):
    """Click 'Remove' on the named product card on the inventory page."""
    wait_for_inventory(page)
    btn = product_card(page, name).locator("button")
    btn_text = btn.inner_text().strip()
    assert btn_text == "Remove", f"Expected 'Remove' button for '{name}', got '{btn_text}'"
    btn.click()


def remove_from_cart(page, name):
    """Click 'Remove' on the named item inside Your Cart."""
    btn = product_card(page, name).locator("button")
    btn_text = btn.inner_text().strip()
    assert btn_text == "Remove", f"Expected 'Remove' button in cart for '{name}', got '{btn_text}'"
    btn.click()


def continue_shopping(page):
    """Click Continue Shopping in the cart and wait for inventory."""
    page.locator('[data-test="continue-shopping"]').click()
    wait_for_inventory(page)


def go_to_checkout(page):
    """Click Checkout from Your Cart and wait for Checkout: Your Information."""
    page.locator('[data-test="checkout"]').click()
    page.wait_for_url("**/checkout-step-one.html")
    page.locator('[data-test="firstName"]').wait_for(state="visible")


def fill_checkout(page, first_name, last_name, postal_code, submit=True):
    """Fill Checkout: Your Information fields and optionally click Continue."""
    page.fill('[data-test="firstName"]', first_name)
    page.fill('[data-test="lastName"]', last_name)
    page.fill('[data-test="postalCode"]', postal_code)
    if submit:
        page.click('[data-test="continue"]')


def read_item_total(page):
    """Read and parse the Item total float from Checkout: Overview."""
    loc = page.locator('[data-test="subtotal-label"]')
    loc.wait_for(state="visible")
    text = loc.inner_text().strip()
    return parse_price(text.split("$")[-1]), text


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


# =============================================================================
# Batch 2: Products + Product details (TC_019 - TC_042)
# =============================================================================

def tc_019(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    return assert_products_page(page)


def tc_020(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    select_sort(page, "Name (Z to A)")
    select_sort(page, "Name (A to Z)")
    items = get_inventory_items(page)
    assert len(items) == 6, f"Expected 6 cards, got {len(items)}"
    assert items[0]["name"] == "Sauce Labs Backpack" and items[0]["price"] == 29.99, (
        f"Expected first card 'Sauce Labs Backpack ($29.99)', got '{items[0]['name']} ({items[0]['price_text']})'"
    )
    assert items[-1]["name"] == "Test.allTheThings() T-Shirt (Red)" and items[-1]["price"] == 15.99, (
        f"Expected last card 'Test.allTheThings() T-Shirt (Red) ($15.99)', got '{items[-1]['name']} ({items[-1]['price_text']})'"
    )
    return (
        f"First: {items[0]['name']} ({items[0]['price_text']}); "
        f"Last: {items[-1]['name']} ({items[-1]['price_text']}); {len(items)} cards"
    )


def tc_021(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    select_sort(page, "Name (Z to A)")
    items = get_inventory_items(page)
    assert len(items) == 6, f"Expected 6 cards, got {len(items)}"
    assert items[0]["name"] == "Test.allTheThings() T-Shirt (Red)" and items[0]["price"] == 15.99, (
        f"Expected first card 'Test.allTheThings() T-Shirt (Red) ($15.99)', got '{items[0]['name']} ({items[0]['price_text']})'"
    )
    assert items[-1]["name"] == "Sauce Labs Backpack" and items[-1]["price"] == 29.99, (
        f"Expected last card 'Sauce Labs Backpack ($29.99)', got '{items[-1]['name']} ({items[-1]['price_text']})'"
    )
    return (
        f"First: {items[0]['name']} ({items[0]['price_text']}); "
        f"Last: {items[-1]['name']} ({items[-1]['price_text']}); {len(items)} cards"
    )


def tc_022(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    select_sort(page, "Price (low to high)")
    items = get_inventory_items(page)
    assert len(items) == 6, f"Expected 6 cards, got {len(items)}"
    assert items[0]["name"] == "Sauce Labs Onesie" and items[0]["price"] == 7.99, (
        f"Expected first card 'Sauce Labs Onesie ($7.99)', got '{items[0]['name']} ({items[0]['price_text']})'"
    )
    assert items[-1]["name"] == "Sauce Labs Fleece Jacket" and items[-1]["price"] == 49.99, (
        f"Expected last card 'Sauce Labs Fleece Jacket ($49.99)', got '{items[-1]['name']} ({items[-1]['price_text']})'"
    )
    return (
        f"First: {items[0]['name']} ({items[0]['price_text']}); "
        f"Last: {items[-1]['name']} ({items[-1]['price_text']}); {len(items)} cards"
    )


def tc_023(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    select_sort(page, "Price (high to low)")
    items = get_inventory_items(page)
    assert len(items) == 6, f"Expected 6 cards, got {len(items)}"
    assert items[0]["name"] == "Sauce Labs Fleece Jacket" and items[0]["price"] == 49.99, (
        f"Expected first card 'Sauce Labs Fleece Jacket ($49.99)', got '{items[0]['name']} ({items[0]['price_text']})'"
    )
    assert items[-1]["name"] == "Sauce Labs Onesie" and items[-1]["price"] == 7.99, (
        f"Expected last card 'Sauce Labs Onesie ($7.99)', got '{items[-1]['name']} ({items[-1]['price_text']})'"
    )
    return (
        f"First: {items[0]['name']} ({items[0]['price_text']}); "
        f"Last: {items[-1]['name']} ({items[-1]['price_text']}); {len(items)} cards"
    )


def tc_024(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    expected = [
        ("Sauce Labs Backpack", 29.99),
        ("Sauce Labs Bike Light", 9.99),
        ("Sauce Labs Bolt T-Shirt", 15.99),
        ("Sauce Labs Fleece Jacket", 49.99),
        ("Sauce Labs Onesie", 7.99),
        ("Test.allTheThings() T-Shirt (Red)", 15.99),
    ]
    items = get_inventory_items(page)
    actual = [(it["name"], it["price"]) for it in items]
    assert actual == expected, f"Expected catalog {expected}, got {actual}"
    return "All 6 product names and prices matched expected Name (A to Z) list"


def tc_025(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    open_product(page, "Sauce Labs Backpack")
    name, price_text = assert_product_detail(page, 4, "Sauce Labs Backpack", 29.99)
    return f"{page.url} shows {name} at {price_text}"


def tc_026(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    open_product(page, "Sauce Labs Bike Light")
    name, price_text = assert_product_detail(page, 0, "Sauce Labs Bike Light", 9.99)
    return f"{page.url} shows {name} at {price_text}"


def tc_027(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    open_product(page, "Sauce Labs Fleece Jacket")
    name, price_text = assert_product_detail(page, 5, "Sauce Labs Fleece Jacket", 49.99)
    return f"{page.url} shows {name} at {price_text}"


def tc_028(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    wait_for_inventory(page)
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    expected_names = [
        "Sauce Labs Backpack",
        "Sauce Labs Bike Light",
        "Sauce Labs Bolt T-Shirt",
        "Sauce Labs Fleece Jacket",
        "Sauce Labs Onesie",
        "Test.allTheThings() T-Shirt (Red)",
    ]
    cards = page.locator('[data-test="inventory-item"]')
    assert cards.count() == 6, f"Expected 6 product cards, got {cards.count()}"
    page.wait_for_function(
        "() => { const imgs = document.querySelectorAll('img.inventory_item_img'); return imgs.length === 6 && Array.from(imgs).every(i => i.complete && i.naturalWidth > 0); }"
    )

    srcs = []
    for i, expected_name in enumerate(expected_names):
        card = cards.nth(i)
        title = card.locator('[data-test="inventory-item-name"]').inner_text().strip()
        assert title == expected_name, f"Card {i + 1}: expected '{expected_name}', got '{title}'"
        img = card.locator("img.inventory_item_img")
        src = img.get_attribute("src") or ""
        alt = img.get_attribute("alt") or ""
        loaded = img.evaluate("el => el.complete && el.naturalWidth > 0")
        assert loaded, f"Image for '{title}' failed to load (src='{src}')"
        assert alt == expected_name, f"Image alt for card {i + 1}: expected '{expected_name}', got '{alt}'"
        srcs.append(src)

    assert len(set(srcs)) == 6, f"Expected 6 distinct image src values, got {len(set(srcs))}: {srcs}"
    return f"All 6 product images loaded with 6 distinct src values in order"


def tc_029(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    open_product(page, "Test.allTheThings() T-Shirt (Red)")
    page.locator('[data-test="back-to-products"]').click()
    summary = assert_products_page(page)
    items = get_inventory_items(page)
    red_count = sum(1 for it in items if it["name"] == "Test.allTheThings() T-Shirt (Red)")
    assert red_count == 1, f"Expected red shirt to appear once, found {red_count}"
    return f"{summary}; red shirt appears once"


def tc_030(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    select_sort(page, "Price (low to high)")
    items = get_inventory_items(page)
    pair = items[2:4]
    names = {it["name"] for it in pair}
    expected_names = {"Sauce Labs Bolt T-Shirt", "Test.allTheThings() T-Shirt (Red)"}
    assert names == expected_names, f"Expected cards 3 and 4 to be {expected_names}, got {names}"
    assert all(it["price"] == 15.99 for it in pair), (
        f"Expected both cards 3 and 4 at $15.99, got {[it['price_text'] for it in pair]}"
    )
    return f"Cards 3 and 4: {pair[0]['name']} ({pair[0]['price_text']}), {pair[1]['name']} ({pair[1]['price_text']})"


def tc_031(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    select_sort(page, "Name (Z to A)")
    select_sort(page, "Price (low to high)")
    select_sort(page, "Name (A to Z)")
    items = get_inventory_items(page)
    names = [it["name"] for it in items]
    assert len(names) == 6 and len(set(names)) == 6, f"Expected 6 distinct names, got {names}"
    assert names[0] == "Sauce Labs Backpack", f"Expected first 'Sauce Labs Backpack', got '{names[0]}'"
    assert names[-1] == "Test.allTheThings() T-Shirt (Red)", (
        f"Expected last 'Test.allTheThings() T-Shirt (Red)', got '{names[-1]}'"
    )
    return f"6 distinct products after 3 sort changes: {names[0]} ... {names[-1]}"


def tc_032(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    select_sort(page, "Price (high to low)")
    page.locator('[data-test="inventory-item"]').last.locator("img.inventory_item_img").click()
    name, price_text = assert_product_detail(page, 2, "Sauce Labs Onesie", 7.99)
    return f"{page.url} shows {name} at {price_text}"


def tc_033(page, env):
    page.goto(env["QA_URL"])
    base_url = env["QA_URL"].rstrip("/")
    page.goto(f"{base_url}/inventory.html")
    login_btn = page.locator('[data-test="login-button"]')
    assert login_btn.is_visible(), "Expected login form to be displayed when accessing /inventory.html logged out"
    expected_err = "Epic sadface: You can only access '/inventory.html' when you are logged in."
    _, actual = assert_login_error(page, expected_err)
    return f"Blocked signed-out /inventory.html access with error: {actual}"


def tc_034(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Backpack")
    select_sort(page, "Name (Z to A)")
    items = get_inventory_items(page)
    assert items[0]["name"] == "Test.allTheThings() T-Shirt (Red)", (
        f"Expected first item to be red shirt, got '{items[0]['name']}'"
    )
    assert items[0]["button_text"] == "Add to cart", (
        f"Expected red shirt button 'Add to cart', got '{items[0]['button_text']}'"
    )
    assert items[-1]["name"] == "Sauce Labs Backpack", (
        f"Expected last item to be Backpack, got '{items[-1]['name']}'"
    )
    assert items[-1]["button_text"] == "Remove", (
        f"Expected Backpack button 'Remove', got '{items[-1]['button_text']}'"
    )
    remove_items = [it["name"] for it in items if it["button_text"] == "Remove"]
    assert remove_items == ["Sauce Labs Backpack"], f"Expected only Backpack to show Remove, got {remove_items}"
    badge = get_cart_badge(page)
    assert badge == 1, f"Expected cart badge 1, got {badge}"
    return "Only Sauce Labs Backpack shows Remove; red shirt shows Add to cart; badge = 1"


def _verify_product_detail_and_desc(page, env, product_name, expected_id, expected_price, expected_keyword):
    """Shared flow for TC_035-TC_037: capture card description, open detail, verify fields and keyword."""
    login(page, env, user="standard_user", password="secret_sauce")
    card_desc = product_card(page, product_name).locator('[data-test="inventory-item-desc"]').inner_text().strip()
    open_product(page, product_name)
    name, price_text = assert_product_detail(page, expected_id, product_name, expected_price)
    detail_desc = page.locator('[data-test="inventory-item-desc"]').inner_text().strip()
    assert detail_desc == card_desc, (
        f"Expected detail description to match card description.\nCard: {card_desc}\nDetail: {detail_desc}"
    )
    assert expected_keyword.lower() in detail_desc.lower(), (
        f"Expected description to contain '{expected_keyword}' (ignore case), got '{detail_desc}'"
    )
    return f"{page.url} shows {name} at {price_text}; description matched card and contained '{expected_keyword}'"


def tc_035(page, env):
    return _verify_product_detail_and_desc(
        page, env, "Sauce Labs Backpack", 4, 29.99, "carry.allTheThings()"
    )


def tc_036(page, env):
    return _verify_product_detail_and_desc(
        page, env, "Sauce Labs Bike Light", 0, 9.99, "red light"
    )


def tc_037(page, env):
    return _verify_product_detail_and_desc(
        page, env, "Sauce Labs Fleece Jacket", 5, 49.99, "fleece jacket"
    )


def tc_038(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    open_product(page, "Sauce Labs Onesie")
    page.locator('[data-test="add-to-cart"]').click()
    badge = get_cart_badge(page)
    assert badge == 1, f"Expected cart badge 1, got {badge}"
    open_cart(page)
    cart_items = read_cart_items(page)
    assert len(cart_items) == 1, f"Expected 1 item in cart, got {len(cart_items)}: {cart_items}"
    item = cart_items[0]
    assert item["name"] == "Sauce Labs Onesie" and item["qty"] == 1 and item["price"] == 7.99, (
        f"Expected 'Sauce Labs Onesie' qty 1 at $7.99, got {item}"
    )
    return f"Badge = {badge}; cart contains {item['name']} (qty {item['qty']}, {item['price_text']})"


def tc_039(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Bike Light")
    open_product(page, "Sauce Labs Bike Light")
    page.locator('[data-test="remove"]').click()
    add_btn = page.locator('[data-test="add-to-cart"]')
    assert add_btn.is_visible() and add_btn.inner_text().strip() == "Add to cart", (
        "Expected 'Add to cart' button after clicking Remove on detail page"
    )
    assert page.locator('[data-test="remove"]').count() == 0, "Expected Remove button to disappear"
    badge = get_cart_badge(page)
    assert badge == 0, f"Expected cart badge to disappear, got {badge}"
    return "Add to cart replaced Remove on detail page and cart badge disappeared"


def tc_040(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    open_product(page, "Sauce Labs Fleece Jacket")
    page.locator('[data-test="add-to-cart"]').click()
    page.go_back()
    assert_products_page(page)
    jacket_btn = product_card(page, "Sauce Labs Fleece Jacket").locator("button").inner_text().strip()
    assert jacket_btn == "Remove", f"Expected Fleece Jacket button 'Remove', got '{jacket_btn}'"
    badge = get_cart_badge(page)
    assert badge == 1, f"Expected cart badge 1, got {badge}"
    return f"Returned to /inventory.html; Fleece Jacket shows '{jacket_btn}'; badge = {badge}"


def tc_041(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Backpack")
    open_product(page, "Sauce Labs Backpack")
    remove_btn = page.locator('[data-test="remove"]')
    remove_btn.wait_for(state="visible")
    add_count = page.locator('[data-test="add-to-cart"]').count()
    assert remove_btn.is_visible() and remove_btn.inner_text().strip() == "Remove", (
        "Expected Remove button on Backpack detail page"
    )
    assert add_count == 0, f"Expected no Add to cart button on detail page, found {add_count}"
    open_cart(page)
    cart_items = read_cart_items(page)
    assert len(cart_items) == 1, f"Expected 1 item in cart, got {len(cart_items)}: {cart_items}"
    assert cart_items[0]["name"] == "Sauce Labs Backpack" and cart_items[0]["qty"] == 1, (
        f"Expected one Sauce Labs Backpack with qty 1, got {cart_items[0]}"
    )
    return "Only Remove shown on detail page; cart contains Sauce Labs Backpack (qty 1)"


def tc_042(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Bolt T-Shirt")
    add_to_cart(page, "Test.allTheThings() T-Shirt (Red)")
    open_product(page, "Test.allTheThings() T-Shirt (Red)")
    page.locator('[data-test="remove"]').click()
    badge = get_cart_badge(page)
    assert badge == 1, f"Expected cart badge 1, got {badge}"
    open_cart(page)
    cart_items = read_cart_items(page)
    assert len(cart_items) == 1, f"Expected 1 item in cart, got {len(cart_items)}: {cart_items}"
    item = cart_items[0]
    assert item["name"] == "Sauce Labs Bolt T-Shirt" and item["price"] == 15.99, (
        f"Expected only Sauce Labs Bolt T-Shirt at $15.99, got {item}"
    )
    return f"Only {item['name']} remains at {item['price_text']}; badge = {badge}"


# =============================================================================
# Batch 3: Cart (TC_043 - TC_060)
# =============================================================================

def tc_043(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Backpack")
    open_cart(page)
    items = read_cart_items(page)
    badge = get_cart_badge(page)
    assert len(items) == 1, f"Expected 1 item in cart, got {len(items)}: {items}"
    item = items[0]
    assert item["name"] == "Sauce Labs Backpack" and item["qty"] == 1 and item["price"] == 29.99, (
        f"Expected 1 Sauce Labs Backpack at $29.99, got {item}"
    )
    assert badge == 1, f"Expected cart badge 1, got {badge}"
    return f"Your Cart shows {item['qty']} {item['name']} at {item['price_text']}; badge = {badge}"


def tc_044(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    wait_for_inventory(page)
    cards = page.locator('[data-test="inventory-item"]')
    for i in range(cards.count()):
        cards.nth(i).locator("button").click()
    badge = get_cart_badge(page)
    assert badge == 6, f"Expected cart badge 6, got {badge}"
    open_cart(page)
    items = read_cart_items(page)
    names = [it["name"] for it in items]
    assert len(items) == 6 and len(set(names)) == 6, (
        f"Expected 6 distinct cart rows, got {len(items)}: {names}"
    )
    assert all(it["qty"] == 1 for it in items), (
        f"Expected quantity 1 for all rows, got {[it['qty'] for it in items]}"
    )
    return f"Badge = {badge}; cart contains 6 distinct items with quantity 1 each"


def tc_045(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Backpack")
    add_to_cart(page, "Sauce Labs Bike Light")
    remove_from_inventory(page, "Sauce Labs Backpack")
    open_cart(page)
    items = read_cart_items(page)
    badge = get_cart_badge(page)
    assert len(items) == 1, f"Expected 1 item in cart, got {len(items)}: {items}"
    item = items[0]
    assert item["name"] == "Sauce Labs Bike Light" and item["price"] == 9.99, (
        f"Expected only Sauce Labs Bike Light at $9.99, got {item}"
    )
    assert badge == 1, f"Expected cart badge 1, got {badge}"
    return f"Only {item['name']} remains at {item['price_text']}; badge = {badge}"


def tc_046(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Onesie")
    add_to_cart(page, "Sauce Labs Fleece Jacket")
    open_cart(page)
    remove_from_cart(page, "Sauce Labs Onesie")
    items = read_cart_items(page)
    badge = get_cart_badge(page)
    assert len(items) == 1, f"Expected 1 item in cart, got {len(items)}: {items}"
    item = items[0]
    assert item["name"] == "Sauce Labs Fleece Jacket" and item["price"] == 49.99, (
        f"Expected only Sauce Labs Fleece Jacket at $49.99, got {item}"
    )
    assert badge == 1, f"Expected cart badge 1, got {badge}"
    return f"Only {item['name']} remains at {item['price_text']}; badge = {badge}"


def tc_047(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    badges = []
    for name in ("Sauce Labs Bike Light", "Sauce Labs Onesie", "Sauce Labs Backpack"):
        add_to_cart(page, name)
        badges.append(get_cart_badge(page))
    assert badges == [1, 2, 3], f"Expected badge sequence [1, 2, 3], got {badges}"
    return f"Badge incremented sequentially: {badges}"


def tc_048(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Bolt T-Shirt")
    open_cart(page)
    continue_shopping(page)
    assert "/inventory.html" in page.url, f"Expected /inventory.html, got '{page.url}'"
    badge = get_cart_badge(page)
    assert badge == 1, f"Expected badge 1, got {badge}"
    btn_text = product_card(page, "Sauce Labs Bolt T-Shirt").locator("button").inner_text().strip()
    assert btn_text == "Remove", f"Expected 'Remove' on Bolt T-Shirt, got '{btn_text}'"
    return f"Returned to {page.url}; badge = {badge}; Bolt T-Shirt button shows '{btn_text}'"


def tc_049(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    wait_for_inventory(page)
    catalog_price_text = product_card(page, "Sauce Labs Fleece Jacket").locator(
        '[data-test="inventory-item-price"]'
    ).inner_text().strip()
    catalog_price = parse_price(catalog_price_text)
    add_to_cart(page, "Sauce Labs Fleece Jacket")
    open_cart(page)
    items = read_cart_items(page)
    assert len(items) == 1, f"Expected 1 item in cart, got {len(items)}"
    item = items[0]
    assert catalog_price == 49.99 and item["price"] == 49.99, (
        f"Expected both prices $49.99, got catalog={catalog_price_text}, cart={item['price_text']}"
    )
    assert item["qty"] == 1, f"Expected cart quantity 1, got {item['qty']}"
    return f"Catalog price {catalog_price_text} matches cart price {item['price_text']} with qty {item['qty']}"


def tc_050(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    wait_for_inventory(page)
    open_cart(page)
    assert "/cart.html" in page.url, f"Expected /cart.html, got '{page.url}'"
    items = read_cart_items(page)
    badge = get_cart_badge(page)
    assert len(items) == 0, f"Expected 0 product rows in empty cart, got {len(items)}"
    assert badge == 0, f"Expected no cart badge, got {badge}"
    return f"Your Cart at {page.url} has 0 rows and no badge"


def tc_051(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Onesie")
    open_cart(page)
    remove_from_cart(page, "Sauce Labs Onesie")
    items = read_cart_items(page)
    badge = get_cart_badge(page)
    remove_btns = page.locator('button:has-text("Remove")').count()
    assert len(items) == 0, f"Expected 0 rows after removing last item, got {len(items)}"
    assert badge == 0, f"Expected no badge after removing last item, got {badge}"
    assert remove_btns == 0, f"Expected 0 Remove buttons, got {remove_btns}"
    return "Last cart row disappeared; no badge or Remove button remains"


def tc_052(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Backpack")
    add_to_cart(page, "Sauce Labs Onesie")
    open_cart(page)
    page.reload()
    page.locator('[data-test="title"]').wait_for(state="visible")
    items = read_cart_items(page)
    badge = get_cart_badge(page)
    names = [it["name"] for it in items]
    assert names == ["Sauce Labs Backpack", "Sauce Labs Onesie"], (
        f"Expected ['Sauce Labs Backpack', 'Sauce Labs Onesie'], got {names}"
    )
    assert all(it["qty"] == 1 for it in items), (
        f"Expected qty 1 for both rows, got {[it['qty'] for it in items]}"
    )
    assert badge == 2, f"Expected badge 2, got {badge}"
    return f"After reload, both rows persisted with qty 1 each and badge = {badge}"


def tc_053(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Bike Light")
    open_cart(page)
    continue_shopping(page)
    open_product(page, "Sauce Labs Backpack")
    open_cart(page)
    items = read_cart_items(page)
    assert len(items) == 1, f"Expected 1 item in cart, got {len(items)}: {items}"
    item = items[0]
    assert item["name"] == "Sauce Labs Bike Light" and item["qty"] == 1 and item["price"] == 9.99, (
        f"Expected only Sauce Labs Bike Light qty 1 at $9.99, got {item}"
    )
    return f"Cart contains only {item['name']} (qty {item['qty']}, {item['price_text']})"


def tc_054(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Backpack")
    open_cart(page)
    remove_from_cart(page, "Sauce Labs Backpack")
    continue_shopping(page)
    add_to_cart(page, "Sauce Labs Backpack")
    open_cart(page)
    items = read_cart_items(page)
    badge = get_cart_badge(page)
    assert len(items) == 1, f"Expected 1 Backpack row, got {len(items)}: {items}"
    assert items[0]["name"] == "Sauce Labs Backpack" and items[0]["qty"] == 1, (
        f"Expected Sauce Labs Backpack qty 1, got {items[0]}"
    )
    assert badge == 1, f"Expected badge 1, got {badge}"
    return f"Re-added {items[0]['name']} appears once with qty {items[0]['qty']} and badge = {badge}"


def tc_055(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    wait_for_inventory(page)
    cards = page.locator('[data-test="inventory-item"]')
    for i in range(cards.count()):
        cards.nth(i).locator("button").click()
    open_cart(page)

    badges = []
    for _ in range(6):
        page.locator('[data-test="inventory-item"]').first.locator("button").click()
        badges.append(get_cart_badge(page))

    assert badges == [5, 4, 3, 2, 1, 0], f"Expected badge sequence [5, 4, 3, 2, 1, 0], got {badges}"
    remaining = len(read_cart_items(page))
    assert remaining == 0, f"Expected 0 remaining rows, got {remaining}"
    return f"Badge decremented through [5, 4, 3, 2, 1] then disappeared; {remaining} rows remain"


def tc_056(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Onesie")
    open_cart(page)
    continue_shopping(page)
    items = get_inventory_items(page)
    onesie_btns = [it["button_text"] for it in items if it["name"] == "Sauce Labs Onesie"]
    other_btns = [it["button_text"] for it in items if it["name"] != "Sauce Labs Onesie"]
    assert onesie_btns == ["Remove"], f"Expected Onesie button ['Remove'], got {onesie_btns}"
    assert other_btns == ["Add to cart"] * 5, (
        f"Expected 5 other cards to show 'Add to cart', got {other_btns}"
    )
    badge = get_cart_badge(page)
    assert badge == 1, f"Expected badge 1, got {badge}"
    return "Onesie shows Remove only; 5 other cards show Add to cart; badge = 1"


def tc_057(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Bike Light")
    add_to_cart(page, "Sauce Labs Backpack")
    open_cart(page)
    remove_from_cart(page, "Sauce Labs Bike Light")
    page.reload()
    page.locator('[data-test="title"]').wait_for(state="visible")
    items = read_cart_items(page)
    assert len(items) == 1, f"Expected 1 item after reload, got {len(items)}: {items}"
    assert items[0]["name"] == "Sauce Labs Backpack" and items[0]["qty"] == 1, (
        f"Expected exactly 1 Sauce Labs Backpack, got {items[0]}"
    )
    return "Bike Light stayed absent after reload; 1 Sauce Labs Backpack remained"


def tc_058(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Fleece Jacket")
    add_to_cart(page, "Sauce Labs Onesie")
    open_cart(page)
    remove_from_cart(page, "Sauce Labs Fleece Jacket")
    go_to_checkout(page)
    fill_checkout(page, "Ada", "Lee", "600001")
    page.wait_for_url("**/checkout-step-two.html")
    item_total, total_text = read_item_total(page)
    items = read_cart_items(page)
    assert len(items) == 1 and items[0]["name"] == "Sauce Labs Onesie", (
        f"Expected Overview to list only Sauce Labs Onesie, got {items}"
    )
    assert item_total == 7.99, f"Expected Item total $7.99, got '{total_text}'"
    return f"Overview lists only {items[0]['name']}; {total_text}"


def tc_059(page, env):
    login(page, env, user="standard_user", password="secret_sauce")
    add_to_cart(page, "Sauce Labs Backpack")
    open_cart(page)
    qty_loc = page.locator('[data-test="item-quantity"]')
    qty_loc.click()
    page.keyboard.type("9")
    editor_count = page.locator("input, textarea").count()
    assert editor_count == 0, f"Expected no input/textarea quantity editor on cart page, found {editor_count}"
    qty = int(qty_loc.inner_text().strip())
    badge = get_cart_badge(page)
    assert qty == 1, f"Expected quantity to remain 1, got {qty}"
    assert badge == 1, f"Expected badge to remain 1, got {badge}"
    return f"No quantity editor opened; quantity = {qty}; badge = {badge}"


def tc_060(page, env):
    page.goto(env["QA_URL"])
    base_url = env["QA_URL"].rstrip("/")
    page.goto(f"{base_url}/cart.html")
    login_btn = page.locator('[data-test="login-button"]')
    assert login_btn.is_visible(), "Expected login form when accessing /cart.html logged out"
    expected_err = "Epic sadface: You can only access '/cart.html' when you are logged in."
    _, actual = assert_login_error(page, expected_err)
    return f"Blocked signed-out /cart.html access with error: {actual}"
