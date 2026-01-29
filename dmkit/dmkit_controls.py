from playwright.sync_api import Page, Playwright, expect
from enum import Enum
import pytest
from security.auth_dmkit_setup import dmkit_login

class Civ(Enum):
    LIGHT = 1
    FIRE = 2
    WATER = 3
    DARKNESS = 4
    NATURE = 5

class Format(Enum):
    US = "us"
    HYBRID = "hybrid"
    DREAM = "dream"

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

def dmkit_set_format(dm_format:Format,page):
    page.get_by_role("combobox").select_option(dm_format.value)

def test_format_us(login_status:bool,page:Page):
    if login_status:
        dmkit_login(page)
    else:
       page.goto("https://dmkit.vercel.app/")
    dmkit_search_card("polaris", page)
    dmkit_set_format(Format.US, page)
    expect(page.get_by_role("img", name="polaris, the oracle")).to_be_hidden()
    dmkit_set_format(Format.HYBRID, page)
    expect(page.get_by_role("img", name="polaris, the oracle")).to_be_visible()

def test_formats_dream(login_status, page: Page) -> None:
    if login_status:
        dmkit_login(page)
    else:
        page.goto("https://dmkit.vercel.app/")
    dmkit_set_format(Format.DREAM, page)
    page.get_by_role("button", name="Any cost").click()
    page.get_by_role("button", name="3", exact=True).click()
    expect(page.get_by_role("img", name="bolshack dragon")).to_be_visible()