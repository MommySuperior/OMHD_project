from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime, timezone
import json

'''
Below is the function for parsing the HTML sources of the scraped LinkedIn pages.
The function takes a folder path as input and iterates over the JSON files in the folder.
From the HTML in each file the post, post title, and upload date and time are extracted.
Together with the URL and the extraction date and time, all data and metadata are output
as separate JSON files. The original file number is maintained.
'''

def parse_linkedin_content (html_folder): # a parsing function that takes a folder path as input
    
    counter = 0 # a counter to count the number of posts succesfully extracted and stored as new JSON files

    for file in html_folder.glob("*.json"): # a for loop to iterate over the JSON files in the input folder path
        with open(file, "r", encoding="utf-8") as f: # a with stament to open the JSON file in reading mode
            doc = json.load(f) # the JSON file is loaded and stored in the variable `doc`
            
        for url, content in doc.items(): # a for loop to get the URL and the HTML source from the JSON file
            soup = BeautifulSoup(content, 'html.parser') # initializing a beautiful soup object which takes the HTML source and an interpreter
            
            data = None # the value of the variable `data` is set to None by default as a neutral placeholder

            for script in soup.select('script[type="application/ld+json"]'): # a for loop that iterates over all script tags that contain JSON-LD structured data
                try: # a try block to prevent the loop from crashing due to runtime errors
                    candidate = json.loads(script.string) # all JSON-LD structured script elements are stored in the variable `candidate`
                except Exception: # the script continues if no script elements could be found
                    continue

                if candidate.get("@type") == "SocialMediaPosting": # an if statement to set the condition for the entity type to equal a LinkedIn post
                    data = candidate # the script elements that contain LinkedIn posts are stored to the variable `data`
                    break # the break statement makes sure that the script stops looking for other elements if the desired element has been found

            if not data: # the script continues if no post could be found
                continue

            # the date and time of the moment of extraction are stored in the variable `date_c`
            date_c = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

            linkedin_data = { # a dictionary in which the data and metadata of the posts are stored
                "url": url, # the original post URL is stored as the value of the key "url"
                "title": data.get("headline") if data.get("headline") else None, # the title of the LinkedIn post is extracted from the post element and assigned as the value of the key "title"
                "post": data.get("articleBody"), # the post content of the LinkedIn post is extracted from the post element and assigned as the value of the key "post"
                "date posted": data.get("datePublished"), # the upload date of the LinkedIn post is extracted from the post element and assigned as the value of the key "date posted"
                "date extracted": date_c, # the extraction date is stored as the value of the key "date extracted"
                "timezone": "UTC" # the timezone for both the upload and extraction dates is UTC
            }
            
            file_name = file.stem.replace("html", "post") # the word "html" in original file name is replaced with "post" in the new file name
            out = Path(__file__).parent.parent / "data" / "post_json" / "linkedin_json" / f"{file_name}.json" # the output path to which the new JSON files are written
            
            with open(out, "w", encoding="utf-8") as f: # a with statement to open the output path to the new file in writing mode
                json.dump(linkedin_data, f, ensure_ascii=False, indent=4) # the post and corresponding metadata are written to the new file
                counter = counter + 1 # 1 is added to the counter if the post was succesfully extracted and stored to the new file
    print(f"Total number of posts and metadata extracted: {counter}") # prints the number of succesfully extracted and stored posts

linkedin_html = Path(__file__).parent.parent / "data" / "html_json" / "linkedin_html" # the input path to the folder with JSON files containing the scraped LinkedIn HTML sources
parsed_results = parse_linkedin_content(linkedin_html) # the folder path is loaded into the function