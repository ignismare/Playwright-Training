import re

import pytest
from playwright.sync_api import Page, Playwright, expect
from security.auth_dmkit_setup import dmkit_login
import dmkit.dmkit_controls as dmkit

def setup(playwright: Playwright, browser, headless):
    match browser:
        case "Chrome":
            browser = playwright.chromium.launch(headless=headless)
        case "Firefox":
            browser = playwright.firefox.launch(headless=headless)
        case "Edge":  # the literal edge case
            raise Exception("Edge not supported in Playwright?")
        case _:
            raise Exception("Invalid browser selected")

    context = browser
    page = context.new_page()
    return page


def test_has_title(playwright:Playwright):
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto(url="https://playwright.dev/")
    # Expect a title "to contain" a substring.
    expect(page).to_have_title(re.compile("Playwright"))


def test_get_started_link(page: Page):
    page.goto(url="https://playwright.dev/")

    # Click the get started link.
    page.get_by_role("link", name="Get started").click()

    # Expects page to have a heading with the name of Installation.
    expect(page.get_by_role("heading", name="Installation")).to_be_visible()


def test_example(page: Page) -> None:
    page.goto("https://www.random.org/dice/")
    page.get_by_role("combobox").select_option("19")
    page.get_by_role("button", name="Roll Dice").click()
    expect(page.locator("#invisible")).to_contain_text("19")

testdata = (["1","Chrome"],
            ["3","Chrome"],
            ["5","Chrome"],
            ["60","Chrome"],
            ["61","Chrome"], #meant to fail, see what happens
            ["1","Firefox"],
            ["3","Firefox"],
            ["5","Firefox"],
            ["60","Firefox"],
            #no options for edge?
            )
@pytest.mark.parametrize("amount, browser",testdata)
def test1(amount,browser, playwright:Playwright):
    page = setup(playwright,browser, headless=False)
    page.goto(url="https://www.random.org/dice/")

    #find the list, pick an option
    #listbox_dice_amount = page.locator("[name= num]")
    #listbox_dice_amount = page.get_by_text("2", exact=True)
    listbox_dice_amount = page.get_by_role("combobox")
    listbox_dice_amount.select_option(amount)

    #click "Roll dice"
    page.get_by_role("button", name="Roll Dice",exact=True).click()

    #wait for the next page to load,
    # check if there's a text that appropriate number of dice was rolled
    if amount == "1":
        expect(page.get_by_text("You rolled 1 die:",exact=True)).to_be_visible()
    else:
        expect(page.get_by_text("You rolled "+ amount +" dice:", exact=True)).to_be_visible()


def test_calculator(page: Page) -> None:
    page.goto("https://www.desmos.com/scientific?lang=pl")
    page.get_by_role("button", name="1").click()
    page.get_by_role("button", name="9").click()
    page.get_by_role("button", name="Mnożenie").click()
    page.get_by_role("button", name="4").click()
    expect(page.get_by_label("Lista wyrażeń")).to_contain_text("76")


def test_make_deck(playwright: Playwright) -> None:
    page = setup(playwright, browser="Chrome", headless=False)
    dmkit_login(page)
    dmkit.dmkit_create_deck("test_deck",page)
    dmkit.dmkit_add_card("hanusa, radiance elemental",4,page)


def test_search(page: Page) -> None:
    page.goto("https://dmkit.vercel.app/")
    dmkit.dmkit_search_card("hanusa",page)
    expect(page.get_by_role("img", name="hanusa, radiance elemental")).to_be_visible()


def test_deck_add_remove(page: Page) -> None:
    dmkit_login(page)
    page.get_by_role("button", name="Decks").click()
    page.get_by_text(text="test_deck").first.click()
    dmkit.dmkit_add_card("deathliger, lion of chaos",3,page)
    dmkit.dmkit_remove_card("deathliger, lion of chaos",3,page)

def test_filtering(page: Page) -> None:
    page.goto("https://dmkit.vercel.app/")
    page.get_by_role("button", name="Any tier").click()
    page.get_by_role("button", name="3").click()
    expect(page.get_by_role("img", name="aqua sniper")).to_be_hidden()

def test_formats(playwright: Playwright) -> None:
    page = setup(playwright, browser="Chrome", headless=False)
    page.goto("https://dmkit.vercel.app/")
    page.get_by_role("combobox").select_option("dream")
    page.get_by_role("button", name="Any cost").click()
    page.get_by_role("button", name="3", exact=True).click()
    expect(page.get_by_role("img", name="bolshack dragon")).to_be_visible()

def test_deck_count(page: Page) -> None:
    dmkit_login(page)
    #enter the decks section, check if 4 Light cards are present in the deck
    page.get_by_role("button", name="Decks").click()
    page.locator(".svelte-1ww88es").first.click()
    dmkit.dmkit_check_total_amount(4,page)
    dmkit.dmkit_check_civ_amount(dmkit.Civ.LIGHT, 4, page)

    #add 2 Fire/Nature cards to the deck
    dmkit.dmkit_search_card("gonta",page)
    dmkit.dmkit_add_card("gonta, the warrior savage", 2, page)

    #check if the deck contains 6 cards, including 4 light cards, 2 fire cards, 2 nature cards (multi counts for both)
    dmkit.dmkit_check_total_amount(6, page)
    dmkit.dmkit_check_civ_amount(dmkit.Civ.LIGHT, 4, page)
    dmkit.dmkit_check_civ_amount(dmkit.Civ.FIRE, 2, page)
    dmkit.dmkit_check_civ_amount(dmkit.Civ.NATURE, 2, page)

    #remove the two multi cards
    dmkit.dmkit_remove_card("gonta, the warrior savage",2,page)

    #check if the numbers returned to previous values
    dmkit.dmkit_check_total_amount(4, page)
    dmkit.dmkit_check_civ_amount(dmkit.Civ.LIGHT, 4, page)
    dmkit.dmkit_check_civ_amount(dmkit.Civ.FIRE,0,page)
    dmkit.dmkit_check_civ_amount(dmkit.Civ.NATURE, 0, page)


def test_card_count_hover(page: Page) -> None:
    dmkit_login(page)
    #enter the decks section
    page.get_by_role("button", name="Decks").click()
    page.locator(".svelte-1ww88es").first.click()

    #enter the stats section, hover over the 7-cost card bar
    page.get_by_role("button", name="Stats").click()
    page.locator('xpath=// *[ @ id = "chart-19c805f0aac55"] / div / div / svg / svg[3]').hover() #<- error here, can't find element

    #check if hovering shows the element
    expect(page.locator('xpath=// *[ @ id = "chart-0.3w5m2ls3dk6"] / div[2]')).to_be_visible() #may be wrong too


