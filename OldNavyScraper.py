from splinter import Browser
from bs4 import BeautifulSoup
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import pandas as pd
from urllib.parse import urlparse, parse_qs

def remove_dollar(word):
    return float(word.replace('$', ''))

today = datetime.today()
today_date = today.strftime("%Y-%m-%d")

def OldNavyScraper(row):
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

    #Find all elements with data-testid='grid-root'
    parent_grid_root = soup.find("div", {"data-testid": "grid-root"})
    if parent_grid_root:
        grid_roots = parent_grid_root.select("div[data-testid='grid-root'] > div")  # Adjust selector based on actual structure
    else:
        parent_grid_root = soup.find('section')
        grid_roots = parent_grid_root = soup.find_all('div', {'spacing': '0.5'})

    data_list = []
    skipped_rows = 0
    for grid_root in grid_roots:
        #Initial try statement to pull data, if it doens't work, it doesn't add it to the dataframe
        try:
            has_deal = True
            title = grid_root.find("a", class_='css-0').text
            url = grid_root.find('a', href=True)['href']
            parsed_url = urlparse(url)

            # Extract query parameters
            query_params = parse_qs(parsed_url.query)

            # Get the values for product id
            pid = query_params.get('pid', [None])[0]
            #Other Initial pulling data, if their is no product-price__strike, that means there is no deal on that specific frame, so it will do an exception
            try:
                old_price = grid_root.find('span', class_= 'product-price__strike').text
                new_price = grid_root.find('span', class_= 'product-price--pdp product-price__same-line').text

                #This exception is created because their was No Deal found so old price and new price are the same
            except:
                has_deal = False
                old_price = grid_root.find('span').text
                new_price = old_price
            new_price = remove_dollar(new_price)
            old_price = remove_dollar(old_price)
            dollars_off = round((old_price - new_price),2)
            percent_off = round(((dollars_off / old_price) * 100), 2)
            image = grid_root.find('img')
            if(image):
                if row['brand_id'] == 'B01':
                    image_url = 'https://oldnavy.gap.com' + image['src']
                elif row['brand_id'] == 'B03':
                    image_url = 'https://www.gap.com' + image['src']
            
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
                    'url':url,
                   'image_url':image_url}
            data_list.append(data)
        #This exception is created because their was a general data error
        except:
            skipped_rows += 1
    print(f"Number of skipped rows in {skipped_rows}")
    #Close the browser
    driver.quit()

    return data_list

    