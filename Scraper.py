from bs4 import BeautifulSoup
import time
from selenium import webdriver
from datetime import datetime
from urllib.parse import urlparse, parse_qs

def remove_dollar(word):
    return float(word.replace('$', ''))

today = datetime.today()
today_date = today.strftime("%Y-%m-%d")

def BananaRepublicScraper(row):
    #getting url
    web_url = row['url']
    #setting up chrome driver
    driver = webdriver.Chrome()

    #Visit the page
    driver.get(web_url)

    #Setting Parametes, Scroll Pause time allows page to load, and scroll amount scrolls down the page 1500 pixels
    scroll_amount = 1500
    scrolled_distance = 0

    time.sleep(2)

    scroll_height = driver.execute_script("return document.body.scrollHeight;")

    while scroll_height >= scrolled_distance:
        driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
        scrolled_distance += scroll_amount
        time.sleep(.5)
        scroll_height = driver.execute_script("return document.body.scrollHeight;")

    #If the scroll_height becomes less than the scrolled distance, that means we have loaded up the whole page and loaded up all the Data
    print("Reached the bottom of the page.")


    #Extract the page source and parse it
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')
    main_div = soup.find("div", id="main-content")

    #Each individual Item on the Banana Republic Site
    cards = main_div.find_all("div", class_='plp_product-card')
 

    data_list = []
    skipped_rows = 0
    for card in cards:
        #Initial try statement to pull data, if it doens't work, it doesn't add it to the dataframe
        try:
            # Has deal is automatically set to try, turns to false if it can find the two span elements
            has_deal = True

            #gets the Title and the Product ID from the element
            title = card.find("h3").text
            pid = card.get("id").strip('product')

            # Two different Spans for the prices pulled
            try:
                old_price = card.find('span', class_='fds__core-web-original-price').text
                new_price = card.find('span', class_='fds__core-web-price-small').text

                #This exception is created because their was No Deal found so old price and new price are the same
            except:
                has_deal = False
                old_price = card.find('span', class_='fds__core-web-price-small').text
                new_price = old_price

            # Gets Deal info and math
            new_price = remove_dollar(new_price)
            old_price = remove_dollar(old_price)
            dollars_off = round((old_price - new_price),2)
            percent_off = round(((dollars_off / old_price) * 100), 2)

            #Organizes it as a dictionary
            data = {'Title':title, 
                    'Original Price':old_price, 
                    'Discounted Price':new_price,
                    'Dollars Off':dollars_off, 
                    'Percent Off':percent_off,
                    'Has Deal':has_deal, 
                    'product_id':pid, 
                    'category_id':row['category_id'], 
                    'Brand':row['brand_id'],
                    'person_id':row['person_id'],
                    'date':today_date,
                   }
            data_list.append(data)
        #This exception is created because their was a general data error
        except Exception as e:
            print(e)
            skipped_rows += 1
    print(f"Number of skipped rows in {skipped_rows}")
    #Close the browser
    driver.quit()

    return data_list

    