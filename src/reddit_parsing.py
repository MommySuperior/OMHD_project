from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime, timezone
import json

'''
Below is the function for parsing the HTML sources of the scraped Reddit pages.
The function takes a folder path as input and iterates over the JSON files in the folder.
From the HTML in each file the post, post title, and upload date and time are extracted.
Together with the URL and the extraction date and time, all data and metadata are output
as separate JSON files. The original file number is maintained.
'''

def parse_reddit_content (html_folder): # a parsing function that takes a folder path as input

    counter = 0 # a counter to count the number of posts succesfully extracted and stored as new JSON files
    
    for file in html_folder.glob("*.json"): # a for loop to iterate over the JSON files in the input folder path
        with open(file, "r", encoding="utf-8") as f: # a with stament to open the JSON file in reading mode
            doc = json.load(f) # the JSON file is loaded and stored in the variable `doc`
            
        for url, content in doc.items(): # a for loop to get the URL and the HTML source from the JSON file
            soup = BeautifulSoup(content, 'html.parser') # initializing a beautiful soup object which takes the HTML source and an interpreter
            header = soup.find("h1") # the title of the post is stored in the variable `header`
            
            post_container = soup.find("shreddit-post-text-body") # the post container is stored in the variable `post_container`
            post = None # the value of the variable `post` is set to None by default as a neutral placeholder
            
            if post_container: # an if statement with the condition if there is a post_container
                post = post_container.find("div", {"slot": "text-body"}) # the text body inside the post container is stored in the variable `post`
            if not post: # an if statement with the condition if there is not post
                continue # if no post can be found in the HTML source, the script continues with `post` as None
            
            post_element = soup.find("shreddit-post") # the shreddit-post element is stored in the variable `post_element`
            time_tag = post_element.find("time") if post_element else None # the time tag inside the shreddit-post element is stored in the variable `time_tag`
            
            # the upload date and time of the post are extracted from the post element "time" if present and stored in the variable `date_p`
            date_p = time_tag.get("datetime") if time_tag and time_tag.has_attr("datetime") else None
            
            # the date and time of the moment of extraction are stored in the variable `date_c`
            date_c = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
            
            reddit_data = { # a dictionary in which the data and metadata of the posts are stored
                "url": url, # the original post URL is stored as the value of the key "url"
                "title": header.get_text(strip=True) if header else None, # the post title is extracted from the h1 element and assigned as the value of the key "title"
                "post": post.get_text("\n", strip=True) if post else None, # the post content is extracted from the text body and assigned as the value of the key "post"
                "date posted": date_p, # the upload date is stored as the value of the key "date posted"
                "date extracted": date_c, # the extraction date is stored as the value of the key "date extracted"
                "timezone": "UTC" # the timezone for both the upload and extraction dates is UTC
                }
            
            file_name = file.stem.replace("html", "post") # the word "html" in original file name is replaced with "post" in the new file name
            out = Path(__file__).parent.parent / "data" / "post_json" / "reddit_json" / f"{file_name}.json" # the output path to which the new JSON files are written
            
            with open(out, "w", encoding="utf-8") as f: # a with statement to open the output path to the new file in writing mode
                json.dump(reddit_data, f, ensure_ascii=False, indent=4) # the post and corresponding metadata are written to the new file
                counter = counter + 1 # 1 is added to the counter if the post was succesfully extracted and stored to the new file
    print(f"Total number of posts and metadata extracted: {counter}") # prints the number of succesfully extracted and stored posts

reddit_html = Path(__file__).parent.parent / "data" / "html_json" / "reddit_html" # the input path to the folder with JSON files containing the scraped Reddit HTML sources
parsed_results = parse_reddit_content(reddit_html) # the folder path is loaded into the function
