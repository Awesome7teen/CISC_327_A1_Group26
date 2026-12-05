import re
from uuid import uuid4
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:5000"

def test_returning_equipment_restores_available_stick(page: Page):
    suffix = uuid4().hex[:10]
    equipment_name = f"Camera {suffix}"
    renter_email = f"renter-{suffix}@example.com"

    page.goto(f"{BASE_URL}/ui/equipment")
    page.get_by_label("Name", exact = True).fill(equipment_name)
    page.get_by_label("Category", exact = True).fill("Photography")
    page.get_by_label("Total Units").fill("1")
    page.get_by_role("button", name = "Add Equipment").click()

    equipment_row = page.get_by_role("row").filter(has_text = equipment_name)
    equipment_id = equipment_row.get_by_role("cell").nth(0).inner_text()

    page.goto(f"{BASE_URL}/ui/renters")
    page.get_by_label("Name", exact = True).fill(f"Renter {suffix}")
    page.get_by_label("Email").fill(renter_email)
    page.get_by_role("button", name = "Add Renter").click()

    renter_row = page.get_by_role("row").filter(has_text = renter_email)
    renter_id = renter_row.get_by_role("cell").nth(0).inner_text()

    page.goto(f"{BASE_URL}/ui/rentals")
    page.get_by_label("Equipment ID").fill(equipment_id)
    page.get_by_label("Renter ID").fill(renter_id)
    page.get_by_role("button", name = "Check out").click()

    rental_row = page.locator("tr").filter(has = page.locator("td:nth-child(2)").and_(page.get_by_role("cell", name = equipment_id, )))
    expect(rental_row.get_by_role("cell").nth(2)).to_have_text(renter_id)
    return_button = rental_row.get_by_role("button", name = "Return", exact = True)
    expect(return_button).to_be_visible()

    page.goto(f"{BASE_URL}/ui/equipment")
    expect(equipment_row.get_by_role("cell").nth(4)).to_have_text("0")

    page.goto(f"{BASE_URL}/ui/rentals")
    return_button.click()

    expect(rental_row.get_by_role("cell").nth(5)).to_have_text(re.compile(r"^\d{4}-\d{2}-\d{2}$"))
    expect(return_button).to_have_count(0)

    page.goto(f"{BASE_URL}/ui/equipment")
    expect(equipment_row.get_by_role("cell").nth(4)).to_have_text("1")

def test_add_equipment_rejects_zero_total_units(page: Page):
    equipment_name = f"Tripod {uuid4().hex[:10]}"

    page.goto(f"{BASE_URL}/ui/equipment")
    page.get_by_label("Name", exact = True).fill(equipment_name)
    page.get_by_label("Category", exact = True).fill("Photography")

    total_units = page.get_by_label("Total Units")
    total_units.fill("0")
    page.get_by_role("button", name = "Add Equipment").click()

    expect(total_units).to_be_focused()
    assert total_units.evaluate("(input) => input.validity.rangeUnderflow")

    equipment_row = page.get_by_role("row").filter(has_text = equipment_name)
    expect(equipment_row).to_have_count(0)

    page.reload()
    expect(equipment_row).to_have_count(0)

    
