from uuid import uuid4

from playwright.sync_api import expect

BASE = "http://127.0.0.1:5052/app"


def test_directory_search_filter_and_detail(page):
    page.goto(f"{BASE}/directory.html", wait_until="domcontentloaded")
    page.locator("#facultySearch").fill("Computer Architecture")
    page.locator("#departmentFilter").select_option(
        "Computer Science and Engineering"
    )

    card = page.get_by_role("article").filter(
        has_text="Dr. Sakali Raghavendra Kumar"
    )
    expect(card).to_be_visible()
    expect(
        page.get_by_text("Dr. Sree Hari Veeramachaneni", exact=True)
    ).to_have_count(0)

    card.get_by_role("link", name="View profile").click()
    expect(
        page.get_by_role("heading", name="Dr. Sakali Raghavendra Kumar")
    ).to_be_visible()


def test_faculty_registration_and_sign_in(page):
    username = f"review-{uuid4().hex[:10]}"
    email = f"{username}@example.com"
    password = "FacultyHub-Test-2026!"

    page.goto(f"{BASE}/register.html", wait_until="domcontentloaded")
    for field, value in {
        "username": username,
        "email": email,
        "password": password,
        "confirmPassword": password,
    }.items():
        page.locator(f"#{field}").fill(value)

    page.locator("#registerBtn").click()
    expect(page.get_by_role("alert")).to_contain_text("Account created")

    page.locator("#email").fill(email)
    page.locator("#password").fill(password)
    page.locator("#loginBtn").click()
    expect(page).to_have_url(f"{BASE}/dashboard.html")


def test_admin_approval_makes_profile_public(page):
    page.goto(f"{BASE}/index.html", wait_until="domcontentloaded")
    page.get_by_role("button", name="Try administrator demo").click()

    status_filter = page.locator("#statusFilter")
    expect(status_filter).to_have_value("unverified")
    status_filter.select_option("")

    row = page.get_by_role("row").filter(has_text="Demo Faculty Member")
    row.get_by_role("link", name="Review profile").click()
    expect(page.locator("#reviewActions")).to_be_visible()

    mark_for_review = page.get_by_role("button", name="Mark for review")
    if mark_for_review.is_visible():
        mark_for_review.click()

    page.get_by_role("button", name="Verify and publish").click()
    expect(page.locator("#reviewStatus")).to_have_text("Verified")

    page.goto(f"{BASE}/directory.html", wait_until="domcontentloaded")
    page.locator("#facultySearch").fill("Demo Faculty Member")
    expect(
        page.get_by_role("heading", name="Demo Faculty Member")
    ).to_be_visible()