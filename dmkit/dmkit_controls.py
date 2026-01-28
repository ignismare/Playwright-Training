from playwright.sync_api import Page, Playwright, expect
from enum import Enum

class Civ(Enum):
    LIGHT = 1
    FIRE = 2
    WATER = 3
    DARKNESS = 4
    NATURE = 5

def dmkit_create_deck(name: str, page: Page):
    #create a new deck with the desired name
    page.get_by_role("button", name="Decks").click()
    page.get_by_role("button", name="").click()
    page.get_by_role("textbox").nth(1).click()
    page.get_by_role("textbox").nth(1).fill(name)

    #check if the deck was created and named correctly
    page.get_by_role("button", name="Stats").click()
    expect(page.locator("body")).to_match_aria_snapshot("- text: "+name)

    #close the stats section
    page.get_by_role("button", name="✕").nth(1).click()

def dmkit_search_card(name: str, page: Page):
    page.get_by_role("textbox", name="Name, effect...").click()
    page.get_by_role("textbox", name="Name, effect...").fill(name)

def dmkit_add_card(name: str, amount: int, page: Page):
    dmkit_search_card(name,page)
    #add one copy
    page.get_by_role("img", name=name).click()

    #add more if you need more
    if amount > 1:
        for i in range(amount-1):
            page.get_by_role("img", name=name).first.click()

    #check if the cards are visible in the deck
    expect(page.get_by_role("img", name=name).first).to_be_visible()

def dmkit_remove_card(name: str, amount: int, page: Page):
    #remove as many copies as needed
    for i in range(amount):
        page.get_by_role("img", name=name).last.click(button="right")

def dmkit_check_total_amount(amount: int, page: Page):
    expect(page.locator(".component.svelte-8mn95l > div:nth-child(2) > div").first).to_contain_text(str(amount))

def dmkit_check_civ_amount(civ: Civ, amount: int, page: Page):
        expect(page.locator(".one-half > div:nth-child("+str(civ.value)+")").first).to_contain_text(str(amount))