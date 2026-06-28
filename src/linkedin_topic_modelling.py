from pathlib import Path
from bertopic import BERTopic
from umap import UMAP
from sklearn.feature_extraction.text import CountVectorizer
from sentence_transformers import SentenceTransformer
from hdbscan import HDBSCAN
from bertopic.vectorizers import ClassTfidfTransformer
import os

'''
Below are a function for loading the files in the LinkedIn subset into the script, 
a pipeline of submodels to apply transformer-based topic modelling to this subset,
and code for creating visualizations, including a document representation map
and a hierarchical topic tree. These visualizations are stored in the folder /output/figures.
The script also prints the topics and topic representations.
'''

def load_posts(folder_path): # a function for loading the posts in a subset and storing them in a list
    posts = [] # an empty list to which posts can be appended
    for filename in os.listdir(folder_path): # a for loop to iterate over the files in the LinkedIn subset
        if filename.endswith(".txt"): # and if statement to set a conditional for text files only
            file_path = os.path.join(folder_path, filename) # the file path is appended to the folder path and stored in a variable
            with open(file_path, "r", encoding="utf-8") as f: # a with statement to open the file path in reading mode
                posts.append(f.read()) # appends the document content to the list stored in variable `posts`

    print(f"Loaded documents: {len(posts)}") # prints the loaded documents
    print(f"Empty documents: {sum(1 for p in posts if not p.strip())}") # prints the empty documents
    return posts # returns the list with the documents

linkedin_text_files = Path(__file__).parent.parent / "data" / "post_txt" / "linkedin_txt" # the file path to the LinkedIn subset

linkedin_posts = load_posts(linkedin_text_files) # applying the file loading function to the LinkedIn subset

platform_stopwords = ["ll"] # a custom stopwords list is stored to the variable `platform_stopwords`

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2" # the embedding model vectorizes sentences and paragraphs in the text documents
)
umap_model = UMAP( # a submodel for dimensionality reduction
    n_neighbors=5, # the number of nearest neighbors is lowered from 15 to 5 to prevent smaller topics from becoming outliers
    n_components=5, # the number of dimensions is increased from 2 to 5 to miantain dense local information
    min_dist=0.0, # the minimum distance between data points is set to 0.0 by default
    metric='cosine', # the cosine formula is used to measure the angles between vectors
    random_state=42 # the seed is set to 42 to ensure the results are the same each time the script is ran
)
hdbscan_model = HDBSCAN( # a submodel for clustering
    min_cluster_size=5, # the minimum cluster size is set to at least 5 documents per cluster
    min_samples=4, # the minimum sample size is lowered from 5 to 4 for less conservative clustering
    metric='euclidean', # the euclidean formula is used since the embeddings have already been reduced to a low-dimensional space
    cluster_selection_method='leaf', # the cluster selection method `leaf` results in more evenly sized and highly specific topics
    prediction_data=True # prediction data is enabled by default
)
vectorizer_model = CountVectorizer( # a vectorizer model for creating a bag-of-words matrix for each cluster
    stop_words=list( # the custom stopwords list is added to the standard English stopwords list below
    set(CountVectorizer(stop_words="english").get_stop_words()).union(platform_stopwords)), 
    ngram_range=(1, 1), # to avoid repetition in the topic words, the ngram-range is set to 1, 1
    min_df=3, # topic words that occur in less than 3 of the documents in the topic are removed form the topic representation
    max_df=0.8 # words that occur in over 80% of the documents are removed from the topic representation
) 
ctfidf_model = ClassTfidfTransformer( # a topic extraction model for calculating TF-IDF values on the cluster-level rather than globally
    reduce_frequent_words=True # frequent words are removed from the topic word representations 
) 

topic_model = BERTopic( # each model is added to a pipeline
    embedding_model=embedding_model,
    umap_model=umap_model,
    hdbscan_model=hdbscan_model,
    vectorizer_model=vectorizer_model,
    ctfidf_model=ctfidf_model,
)

# fitting the models on the LinkedIn documents, generating topics, and storing the topics and probabilities as variables
topics, probabilities = topic_model.fit_transform(linkedin_posts)

# applying the topic model for hierarchical clustering 
hierarchical_topics = topic_model.hierarchical_topics(linkedin_posts)

# storing topic-word representations as a CSV file
topic_info = topic_model.get_topic_info()
topic_info.to_csv(Path(__file__).parent.parent / "output" / "topics" / "linkedin_topics.csv", index=False)

# visualization document representation map
# storing the document representation map as an interactive HTML figure
topic_model.visualize_documents(linkedin_posts).write_html(Path(__file__).parent.parent / "output" / "figures" / "linkedin_documents.html")
# storing the document representation map as a static PNG figure
topic_model.visualize_documents(linkedin_posts).write_image(Path(__file__).parent.parent / "output" / "figures" / "linkedin_documents.png")

# visualization topic hierarchy
# storing the hierarchical topic tree as an interactive HTML figure
topic_model.visualize_hierarchy(hierarchical_topics=hierarchical_topics).write_html(Path(__file__).parent.parent / "output" / "figures" / "linkedin_hierarchy.html")

print("**********")
print(" LinkedIn ")
print("**********")

# printing the number of LinkedIn topics
print("Number of topics:", len(set(topics)))

# printing the topics and information about each topic
print(topic_model.get_topic_info())

# printing the topic words for each topic
print(f"\nTopic words -1 (outliers/noise): {topic_model.get_topic(-1)}")
print(f"\nTopic words 0: {topic_model.get_topic(0)}")
print(f"\nTopic words 1: {topic_model.get_topic(1)}")
print(f"\nTopic words 2: {topic_model.get_topic(2)}")
print(f"\nTopic words 3: {topic_model.get_topic(3)}")
print(f"\nTopic words 4: {topic_model.get_topic(4)}")
print(f"\nTopic words 5: {topic_model.get_topic(5)}")
print(f"\nTopic words 6: {topic_model.get_topic(6)}")
print(f"\nTopic words 7: {topic_model.get_topic(7)}")
print(f"\nTopic words 8: {topic_model.get_topic(8)}")
print(f"\nTopic words 9: {topic_model.get_topic(9)}")
print(f"\nTopic words 10: {topic_model.get_topic(10)}")
print(f"\nTopic words 11: {topic_model.get_topic(11)}")
print(f"\nTopic words 12: {topic_model.get_topic(12)}")
print(f"\nTopic words 13: {topic_model.get_topic(13)}")
print(f"\nTopic words 14: {topic_model.get_topic(14)}")
print(f"\nTopic words 15: {topic_model.get_topic(15)}")
print(f"\nTopic words 16: {topic_model.get_topic(16)}")
