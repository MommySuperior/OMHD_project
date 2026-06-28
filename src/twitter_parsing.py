from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime, timezone
import json

'''
Below is the function for parsing the HTML sources of the scraped X/Twitter pages.
The function takes a folder path as input and iterates over the JSON files in the folder.
From the HTML in each file the post and upload date and time are extracted.
Together with the URL and the extraction date and time, all data and metadata are output
as separate JSON files. The original file number is maintained.
'''

def parse_twitter_content (html_folder): # a parsing function that takes a folder path as input

    counter = 0 # a counter to count the number of posts succesfully extracted and stored as new JSON files
    
    for file in html_folder.glob("*.json"): # a for loop to iterate over the JSON files in the input folder path
        with open(file, "r", encoding="utf-8") as f: # a with stament to open the JSON file in reading mode
            doc = json.load(f) # the JSON file is loaded and stored in the variable `doc`
            
        for url, content in doc.items(): # a for loop to get the URL and the HTML source from the JSON file
            soup = BeautifulSoup(content, 'html.parser') # initializing a beautiful soup object which takes the HTML source and an interpreter
            post = None # a variable `post` for storing the post content with a default value of None as a neutral placeholder
            date_p = None # a variable `date_p` for storing the upload date of the post with a default value of None as a neutral placeholder

            article = soup.find("article") # the "article" element is stored in the variable `article`

            if article: # an if statement that sets the condition if the found element is "article"
                div = article.find("div", attrs={"dir": "auto"}) # the div tag in the article element that contains the attribute dir="auto" is stored in the variable `div`

                if div: # an if statement that sets the condition if the found element is "div"
                    post = div.get_text("\n", strip=True) # the post content is extracted from the div element and stored in the variable `post`

            for script in soup.find_all("script", type="application/ld+json"): # a for loop that iterates over all script tags that contain JSON-LD structured data
                try: # a try block to prevent the loop from crashing due to runtime errors
                    data = json.loads(script.string) # all JSON-LD structured script elements are stored in the variable `data`

                    if data.get("@type") == "SocialMediaPosting": # an if statement to set the condition for the entity type to equal an X post
                        date_p = data.get("datePublished") # from the post the upload date is extracted and stored in the variable `date_p`
                        break # the break statement makes sure that the script stops looking for other elements if the desired element has been found

                except Exception: # the script continues if no upload date could be found
                    continue

            if not post: # the script continues if no post could be found
                continue
            
            # the date and time of the moment of extraction are stored in the variable `date_c`
            date_c = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z") 
            
            twitter_data = { # a dictionary in which the data and metadata of the posts are stored
                "url": url, # the original post URL is stored as the value of the key "url"
                "title": None, # since X posts don't have a title, the value of the key "title" is set to None
                "post": post.strip() if post else None, # if a post is found, it is stripped of white spaces an stored as the value of the key "post"
                "date posted": date_p, # the upload date is stored as the value of the key "date posted"
                "date extracted": date_c, # the extraction date is stored as the value of the key "date extracted"
                "timezone": "UTC" # the timezone for both the upload and extraction dates is UTC
                }
            
            file_name = file.stem.replace("html", "post") # the word "html" in original file name is replaced with "post" in the new file name
            out = Path(__file__).parent.parent / "data" / "post_json" / "twitter_json" / f"{file_name}.json" # the output path to the new file
            
            with open(out, "w", encoding="utf-8") as f: # a with statement to open the output path to the new file in writing mode
                json.dump(twitter_data, f, ensure_ascii=False, indent=4) # the post and corresponding metadata are written to the new file
                counter = counter + 1 # 1 is added to the counter if the post was succesfully extracted and stored to the new file
    print(f"Total number of posts and metadata extracted: {counter}") # prints the number of succesfully extracted and stored posts

twitter_html = Path(__file__).parent.parent / "data" / "html_json" / "twitter_html" # the input path to the folder with JSON files containing the scraped X HTML sources
parsed_results = parse_twitter_content(twitter_html) # the folder path is loaded into the function