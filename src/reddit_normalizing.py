from pathlib import Path
import json
import os

'''
Below is the function for normalizing the Reddit data.
The function takes JSON files as input and outputs the posts as text files.
A maximum of 220 files is handled to ensure that the number of posts 
per platform is equal for the topic modelling.
'''

reddit_json = Path(__file__).parent.parent / "data" / "post_json" / "reddit_json"
reddit_text = Path(__file__).parent.parent / "data" / "post_txt" / "reddit_txt"

def normalize_reddit_posts(folder_path):

    converted = 0 # a counter for counting the number of converted files
    maximum = 220 # the maximum number of files to be converted

    for file in os.listdir(folder_path): # a for-loop to iterate over the files in the folder reddit_json

        if converted >= maximum: # an if-statement to set the condition for when the maximum of 220 files has been reached
            break # the function stops converting files when the condition in the if-statement has been met

        if file.endswith(".json"): # an if-statement to set the condition for when a file ends with the .json extension
            json_path = os.path.join(folder_path, file) # the file name is appended to the folder path and stored in the variable `json_path`

            with open(json_path, "r", encoding="utf-8") as f: # a with statement for opening the file path in reading mode
                data = json.load(f) # the content of the JSON file is stored in the variable `data`

            title = data.get("title") # the post title is extracted from the JSON file and stored in the variable `title`
            post = data.get("post").removesuffix("\nRead more") # the post content is extracted from the JSON file, the last line is removed, and the post is stored in the variable `post`
            full_post = f"{title}\n\n{post}" # the post and post title are merged into one string and stored in the variable `full_post`

            file_name = Path(file).stem # the filename of the JSON file is stemmed, meaning the .json extension is removed
            new_file_name = file_name + ".txt" # a .txt extension is added to the filename
            txt_path = os.path.join(reddit_text, new_file_name) # the new file name is appended to the output path and stored in the variable `txt_path`

            with open(txt_path, "w", encoding="utf-8") as f: # a with statement to open the output path to the new file in writing mode
                f.write(full_post) # the post content is written to a new text file

            print(f"Converted: {file} -> {new_file_name}") # prints the old filename and the new filename
            converted = converted + 1 # 1 is added to the counter for each converted file
    print(f"Total number of files converted: {converted}") # prints the total number of files converted

normalize_reddit_posts(reddit_json) # the folder path is loaded into the function