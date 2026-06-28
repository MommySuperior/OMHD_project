from playwright.sync_api import sync_playwright
from pathlib import Path
import time
import random
import json

'''
Below is the function for scraping the Reddit pages, which takes a text file as input. 
The function uses a headed browser session and iterates over the URLs to scrape the HTML source of each page.
The URLs and corresponding HTML sources are stored as key-value pairs in JSON files.
'''
reddit_urls = Path(__file__).parent.parent / "data" / "urls_txt" / "reddit_urls.txt" # the path to the text document with URLs to Reddit posts is stored in the variable `reddit_urls`

with open(reddit_urls, "r", encoding="utf-8") as f: # a `with` statement to open reddit_urls.txt for reading
    urls = [line.strip() for line in f if line.strip()] # the URLs are stripped and coverted to list items, which is stored in the variable `urls`
    urls = list(dict.fromkeys(urls)) # the URLs are deduplicted and put into a list, which replaces the previous value of the variable `urls`

print(len(urls), "Reddit URLs stored in total") # prints the total number of URLs in the text document
print(f"First 10 URLs: {urls[:10]}") # prints the first 10 URLs in the text document

def scrape_web_content(urls): # a function that takes a list of URLs as input
    d = 0 # a counter for counting the number of successfully scraped webpages
    with sync_playwright() as p: # a with statement initializing a synchronous instance of Playwright
        browser = p.chromium.launch( # a Chromium browser is launched and storeed in the variable `browser`
            headless=False # enables a headed browser session to lower the risk of detection by anti-bot systems
        ) 

        context = browser.new_context( # the new_context() method creates an isolated browser session inside the browser 
            user_agent=( # a custom user agent is set to mimick requests by a real user
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            ) 
        )

        page = context.new_page() # a browser tab is opened using the .new_page() method

# If the scraper crashes out due to too many requests (429), 
# change n to the number of the last file it scraped +1
# so if the last file was reddit_html_137, change n to 138

        n = 0 # a variable to define the document number
        for i, url in enumerate(urls[n:], start=n): # a for-loop to iterate over the URLs starting from n and assign a number to each URL
            try: # a try block to prevent the loop from crashing due to runtime errors
                page.goto( # the .goto() method navigates to the webpage corresponding to the URL 
                    url, # the URL that the .goto() method navigates to
                    wait_until="networkidle", # a safeguard to wait with scraping until all network activity has ceased so all resources are loaded
                    timeout=60000 # ensures the scraper breaks off after 60 seconds so it will not get stuck when a webpage doesn't properly load
                )

                html = page.content() # the full HTML source is stored as a string to the variable `html`
                out = Path(__file__).parent.parent / "data" / "html_json" / "reddit_html" / f"reddit_html_{i}.json" # the output path to the new JSON file with the scraped HTML source
                
                with open(out, "w", encoding="utf-8") as f: # a with statement to open the output path in writing mode
                    json.dump({url: html}, f, ensure_ascii=False) # the original post URL and the corresponding HTML source are stored as a key-value pair to the new file

                print(f"SUCCESS: {url}") # prints the URL of every webpage that has been successfully scraped
                d = d + 1 # 1 is added every time a web page has been succesfully scraped
                time.sleep(random.uniform(2, 4)) # execution is paused randomly for 2 or 4 seconds in order not to overload the platform server

            except Exception as e: # an except block that handles errors detected during the attempted scraping 
                print(f"ERROR: {url}") # prints the URL that caused the exception
                print(e) # prints the exception

        browser.close() # the browser is closed after the for loop iterated over all URLs in the text document
    
    return d # returns the number of webpages successfully scraped

scraped_results = scrape_web_content(urls) # the file path is loaded into the function

print(f"\nNumber of pages scraped: {scraped_results}") # prints the number of webpages successfully scraped