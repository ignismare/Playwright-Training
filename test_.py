import re

import pytest
from playwright.sync_api import Page, Playwright, expect
from security.auth_dmkit_setup import dmkit_login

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


def test_make_deck(page: Page) -> None:
    dmkit_login(page)
    page.get_by_role("button", name="Decks").click()
    page.get_by_role("button", name="").click()
    page.get_by_role("textbox").nth(1).click()
    page.get_by_role("textbox").nth(1).fill("test_deck")
    page.locator("div:nth-child(2) > div > div > .component.endless > .cards-wrapper").click()
    page.get_by_role("img", name="hanusa, radiance elemental").click()
    page.get_by_role("img", name="hanusa, radiance elemental").first.click()
    page.get_by_role("img", name="hanusa, radiance elemental").first.click()
    page.get_by_role("img", name="hanusa, radiance elemental").first.click()
    page.get_by_role("button", name="Stats").click()
    expect(page.locator(".endless.svelte-c1qkwu")).to_be_visible()
    expect(page.locator("body")).to_match_aria_snapshot("- text: test_deck")

def test_search(page: Page) -> None:
    page.goto("https://dmkit.vercel.app/")
    page.get_by_role("textbox", name="Name, effect...").click()
    page.get_by_role("textbox", name="Name, effect...").fill("hanusa")
    expect(page.get_by_role("img", name="hanusa, radiance elemental")).to_be_visible()


def test_deck_add_remove(page: Page) -> None:
    dmkit_login(page)
    page.get_by_role("button", name="Decks").click()
    page.locator(".svelte-a2h64y").first.click()
    page.get_by_role("img", name="deathliger, lion of chaos").click()
    page.get_by_role("img", name="deathliger, lion of chaos").nth(1).click(button="right")
    page.get_by_role("img", name="deathliger, lion of chaos").click()
    page.get_by_role("img", name="deathliger, lion of chaos").first.click()
    page.get_by_role("img", name="deathliger, lion of chaos").nth(2).click(button="right")
    page.get_by_role("img", name="deathliger, lion of chaos").nth(1).click(button="right")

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
    expect(page.locator(".component.svelte-8mn95l > div:nth-child(2) > div").first).to_contain_text("4")
    expect(page.locator(".civ-segment").first).to_contain_text("4")

    #add 2 Fire/Nature cards to the deck
    page.get_by_role("textbox", name="Name, effect...").click()
    page.get_by_role("textbox", name="Name, effect...").fill("gonta")
    page.get_by_role("img", name="gonta, the warrior savage").click()
    page.get_by_role("img", name="gonta, the warrior savage").first.click()

    #check if the deck contains 6 cards, including 4 light cards, 2 fire cards, 2 nature cards (multi counts for both)
    expect(page.locator(".component.svelte-8mn95l > div:nth-child(2) > div").first).to_contain_text("6")
    expect(page.locator(".civ-segment").first).to_contain_text("4")
    expect(page.locator("div").filter(has_text=re.compile(r"^2$")).first).to_contain_text("2")
    expect(page.locator("div").filter(has_text=re.compile(r"^2$")).nth(1)).to_contain_text("2")

    #remove the two multi cards
    page.get_by_role("img", name="gonta, the warrior savage").nth(2).click(button="right")
    page.get_by_role("img", name="gonta, the warrior savage").nth(1).click(button="right")

    #check if the numbers returned to previous values
    expect(page.locator(".component.svelte-8mn95l > div:nth-child(2) > div").first).to_contain_text("4")
    expect(page.locator(".civ-segment").first).to_contain_text("4")
    expect(page.locator(".one-half > div:nth-child(2)").first).to_contain_text("0")
    expect(page.locator(".one-half > div:nth-child(5)").first).to_contain_text("0")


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


