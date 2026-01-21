from selenium import webdriver
import time
import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os
# ------------------------------------------
from selenium.webdriver.common.by import By
## from selenium.common.exceptions import NoSuchElementException
## We have not implemented a try exception block yet, so misnaming products and creating an error is likely
# ------------------------------------------

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()

intents.message_content = True
intents.members = True

# ------------------------------------------

def find_gpu(search_term):
    url = f"https://www.newegg.com/p/pl?N=4131%20100007709&d={search_term}&page=1&isdeptsrh=1"
    list_price = {}

    se_driver = webdriver.Chrome()
    se_driver.get(url)

    # CSS selectors are used to identify and locate web elements, like id, class, name etc. In
    # This scenario it finds the page number
    page_elem = se_driver.find_element(By.CLASS_NAME, "list-tool-pagination-text").text
    page_num = int(str(page_elem).split("/")[1])
    print(f"There are {page_num} page results for the {search_term}\n")

    se_driver.quit()

    for page_num in range(1, page_num + 1):
        url = f"https://www.newegg.com/p/pl?N=4131%20100007709&d={search_term}&page={page_num}&isdeptsrh=1"
        se_driver = webdriver.Chrome()
        se_driver.get(url)
        se_driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2.3)

        page_list = se_driver.find_elements(By.CSS_SELECTOR, ".item-cells-wrap.border-cells.short-video-box.items-list-view.is-list")
        if not page_list:
            continue
        ''' If the product isn't within the constraints 
        of the listing (in this case the item-cells), then continue'''
        item_cell = se_driver.find_elements(By.CSS_SELECTOR, "div.item-cell")
        for i in item_cell:
            #class selectors must begin with a dot (.)
            item_names = i.find_element(By.CSS_SELECTOR, "a.item-title")
            item_prices = i.find_element(By.CSS_SELECTOR, "li.price-current")

            title = str(item_names.text)
            # ***
            if search_term.lower().replace(" ", "") not in title.lower().replace(" ", ""):
                continue
            # ***
            dec_prices = item_prices.text.replace("$", "").replace(",", "").replace(" ", "")
            # round_price = (dec_prices.split(".")[0])

            # Bug: Get a string error on products with longer lists, or a ValueError: invalid literal for int() with base 10: ''

            float_prices = float(dec_prices)
            # int_prices = int(round_price)
            item_url = item_names.get_attribute("href")


            '''item_list = {"Name" : item_names.text,
                          "Price" : int_prices,
                          "URL Link" : item_names.get_attribute("href")}'''

            list_price[float_prices] = (title, item_url)

        se_driver.quit()


    # Man
    sort_price = dict(sorted(list_price.items()))
    first_five = list(sort_price.items())[:5]

    result_string = f"These are the 5 cheapest options for the {search_term} currently in stock:\n"
    for price, (title, item_url) in first_five:
        result_string += f"**${price}** - [{title}]({item_url})\n---\n"
    return result_string

# ------------------------------------------

bot = commands.Bot(command_prefix='!', intents=intents)
# gpu_role = "Looking for a GPU"
@bot.event
async def on_ready():
    print(f"We are officially online, {bot.user.name}!")
    channel = bot.get_channel(1366086609484910693)

    # await channel.send("We'll be back soon, we're currently undergoing maintenance")

    await channel.send("We are officially online! \n")
    await channel.send("Type: '**!search** *product-name*' to search for the 5 cheapest options on NewEgg")

@bot.event
async def on_member_join(member):
    await member.send(f"Welcome to the server {member.name}")

@bot.command()
async def search(ctx, *, msg):
    await ctx.send(f"Searching for the {msg}.....\n"
                   f"**Please don't interrupt**")
    await ctx.send(find_gpu(msg))

bot.run(token, log_handler=handler, log_level=logging.DEBUG)










