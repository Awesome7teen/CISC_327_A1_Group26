def test_add_renter(page):
    page.goto("http://127.0.0.1:5000/ui/renters")
    page.get_by_label("Name").fill("Nathan Test")
    page.get_by_label("Email").fill("nathan@test.com")
    page.get_by_role("button", name="Add Renter").click()
    assert "Nathan Test" in page.content()


def test_invalid_input(page):
    page.goto("http://127.0.0.1:5000/ui/renters")
    # Name field is required, by leaving it blank we can test for invalid input
    page.get_by_label("Email").fill("invalid@test.com")
    page.get_by_role("button", name="Add Renter").click()
    assert "invalid@test.com" not in page.content()
