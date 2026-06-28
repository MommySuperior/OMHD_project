# Online Mental Health Discourse  
By Roos Kuiper (14957876)  
  
*To view the formatted document in VS Code, press ctrl + shift + V*  
  
## Introduction  
I wrote code to collect, process, and analyze data from Reddit, X (formerly Twitter), and LinkedIn as part of a research project that aims to answer the following research question: In what ways do the affordances of Reddit, X, and LinkedIn produce vernacular and cultural differences in online mental health discourse? Each script contains multiline string literals with a concise explanation of the function of the script and comments to explain each component of the code. The numbers of the files remain constant despite loss of files throughout the coding pipeline, making them easy to navigate. The final dataset consists of three subsets with 220 posts from each platform, to which transformer-based topic modelling is applied. The results from the topic modelling are manually evaluated and used for comparative discourse analysis.
  
## Setup and Running the Code  
**Create a virtual environment**:  
   ```  
   py -m venv .venv   
   ```  
**Activate the virtual environment**:  
   ```  
   .\.venv\Scripts\Activate.ps1  
   ```  
**Install dependencies**:  
   ```  
   pip -m install -r requirements.txt  
   ```  
I do not recommend running the scrapers, as doing so may change the dataset and result in different outcomes for the topic modelling. If you want to run the full pipeline anyways, I suggest running the LinkedIn scraper several times before continuing with parsing, normalization, and topic modelling. However, this process is time-intensive and unnecessary considering the dataset is already present in the project folder.  
  
**Run the scrapers**:  
   ```  
   .\S_auto.ps1  
   ```  
You can rerun the LinkedIn scraper by entering `py linkedin_scraping.py`.  
  
**Run the parsers and the code for normalization**:  
   ```  
   .\PN_auto.ps1  
   ```  
**Run the code for the topic modelling**:  
   ```  
   .\TM_auto.ps1  
   ```  
  
## URL Collection
While the initial plan was to collect URLs from each platform using the Brave Search API, this API has such severe limitations that it is not possible to collect the required number of URLs to conduct the research. Instead, I used the Copy All URLs (Free) Chrome extension (Solís 2023) to semi-automatically collect URLs by manually querying Google using search operators, clicking on each link and using the extension to copy the URLs from each open tab. I pasted the URLs to text documents (see: /data/urls_txt) which are loaded into the scrapers.  
  
I used the following queries for each platform:  
  
**Reddit**:  
site:https://www.reddit.com/r/*/comments/ intitle:"mental health"  
  
**X**:  
site:https://x.com/*/status/ intitle:"mental health"  
  
**LinkedIn**:  
site:https://www.linkedin.com/posts/ intitle:"mental health"  
  
I adjusted the **Chrome settings** as follows:  
Display language: English  
Results language filter: English  
Results region: United States  
  
## Scripts  
You can find all individual scripts in the /src folder.  
  
**Scrapers**  
To collect the HTML code from each web page that corresponds to the collected URLs, I coded scrapers using Playwright (Microsoft 2026). To avoid getting flagged as suspicious by the platforms' anti-bot detection systems, I mimicked real user behaviour using a headed Chromium browser session rather than making raw HTTP requests, a user agent that makes requests appear to come from a regular desktop Chrome browser, randomized intervals between navigating to the web pages in order not to spam the servers, and using the same browser context while browsing the pages to make it look as if the pages are navigated to within one continuous browser session. I added a completion condition to make sure there are no more active network requests before the scraper captures the page. I also added a timeout after 60 seconds as a safeguard, so the code does not get stuck on a page that does not properly load. The URLs and HTML of the scraped web pages are stored as key-value pairs in separate JSON files (see: /data/html_json). In total, 796 web pages were collected, consisting of 265 Reddit pages, 283 X pages, and 248 LinkedIn pages.  
  
**Parsers**   
To extract the posts, upload dates, and where relevant the post titles from the HTML sources, I coded parsers using Beautiful Soup (Richardson 2025). I coded a function that iterates over all JSON files and defined identifiers to find the parts of the HTML that contain the desired content and metadata. For X and LinkedIn, these identifiers refer to JSON-LD blocks inside the HTML, since the posts are truncated in other parts of the HTML. Together with the URL, the extraction date and time, and the timezone, the posts, post titles, and upload dates are stored in new JSON documents (see: /data/post_json). I consciously did not extract any usernames, so users remain fully anonymous when they decide to remove their post. Only public and currently uploaded data will show when a link in the dataset is navigated to.  
  
**Normalization**  
To get a uniform dataset that is suitable for topic modelling, I coded scripts for normalizing the data. The functions in these scripts extract posts and, in the case of Reddit, post titles and convert them to text files. Post title extraction is unnecessary for posts on X and LinkedIn, since posts on X do not contain post titles and titles of posts on LinkedIn are identical to the first line of the post itself. The functions limit conversion to 220 documents to have an equal number of documents per platform for the topic modelling. The text files are stored in /data/post_txt.  
  
**Topic Modelling**  
For the topic modelling, I make use of BERTopic (Grootendorst 2022), which is a Python library meant to create a pipeline of submodels for transformer-based topic modelling. BERTopic is especially useful for noisy, short-form texts like social media posts due to its use of semantic embeddings rather than relying on word co-occurrence alone. The pipeline consists of an embedding model, a dimensionality reduction model, a clustering model, a vectorizer model, and a topic extraction model. I chose not to use the standard representation model, since this model has a tendency to remove abbreviations and other vernacularly relevant topic words from the topic word representations. Below I will further detail the models and parameters applied to the dataset.
  
* Embedding model:  
For transforming the sentences and paragraphs in the text documents into vectors, I used all-MiniLM-L6-v2. This model is a lightweight sentence-transformers model for the semantic embedding of sentences. It is less resource intensive and faster than other embedding models while remaining qualitatively reliable and semantically accurate. 
  
* Dimensionality reduction model:  
I used UMAP, or Uniform Manifold Approximation and Projection, to reduce the high-dimensional embeddings into a low-dimensional space, which improves clustering accuracy and speed. I significantly lowered the number of nearest neighbours from the standard of 15 to 5 to prevent smaller, niche topics from being identified as outliers. I also increased the number of components, also known as the number of dimensions in the output space, from 2 to 5 to sufficiently maintain dense local information for the clustering model to accurately identify topics. I left the minimum distance on 0.0 to ensure separation between clusters and the metric on cosine as this formula is optimal for short-form text analysis due to its measurement of the angle between vectors rather than their magnitude. I set the seed of the random number generator to 42 to ensure that every time the script is run it produces the same outcome.
  
* Clustering model:  
For the clustering of similar data points based on their density, I used HDBSCAN, or Hierarchical Density-Based Spatial Clustering of Applications with Noise. This algorithm is standard for clustering with BERTopic and handles noisy data like social media posts and varying cluster sizes and densities well. I set the minimum cluster size to 5 due to the small size of the dataset and to account for more niche topics. I lowered the minimum sample size from 5 to 4 for less conservative clustering, causing fewer data points to be identified as outliers and increasing the number of topics. Since the embeddings have already been reduced to a low-dimensional space, I used the standard Euclidean formula for the metric. I set the cluster selection method to leaf rather than Excess of Mass, as leaf selects clusters from the lowest levels of the hierarchical tree, which results in more evenly sized and highly specific topics. Therefore, this method is highly suitable for maintaining balanced topic distribution for disorganized and highly diverse data like social media posts. The prediction data is set to True by default.
  
* Vectorizer model:  
I used CountVectorizer to create a bag-of-words matrix for each cluster. This step includes tokenization, cleaning, and stopword removal using a combination of a standard English stopwords list and a custom list for each platform based on topic words from previous tests. Custom stopwords included "don" and "ve" for X and "ll" for LinkedIn. I set the n-gram range to 1, 1 to prevent any excessive repetition in the topic words. I set the minimum document frequency of tokens to 3 to avoid rare words from being assigned as representative of the topic, and the maximum document frequency to 80% to prevent common words from showing up as topic words.
  
* Topic extraction model:  
Lastly, I used c-TF-IDF, or the Class-based Term Frequency-Inverse Document Frequency model. This model merges all documents that belong to the same cluster into one large document and calculates TF-IDF values within these class documents instead of globally. This cluster-level calculation ensures that terms strongly associated with a specific cluster are prioritized in the topic representations, increasing the interpretability of the topic descriptions. I also enabled frequent word reduction to further reduce stopwords and produce more relevant representations.
  
These models and parameters result in 17 topics per platform and 10 topic words per topic. This relatively large number of topics is necessary as to maintain vernacular specificities in the topic words, such as theme-specific abbreviations, and account for the high levels of heterogeneity of social media content.
  
**Visualizations**  
For the visualizations, I generated document cluster maps to demonstrate the relations between clusters and documents and aid in identifying overarching themes in and overlap between topics. These maps are available as interactive Plotly (Plotly 2026) figures using HTML as well as static PNG images (see: /output/figures). The interactive visualizations allow for hovering over the dots that represent the documents to view snippets of these documents, as well as enabling or disabling the visibility of specific topics by clicking them in the index at the top-right of the map. Additionally, I made visualizations of the topic hierarchies, which are also stored in /output/figures. Although these visualizations do not provide substantive insights into overarching themes of the topics, they do support the argument that it is necessary to generate relatively many topics to account for the high level of variety and niche themes in social media content. If the number of topics would be reduced, smaller topics would be swallowed by larger topics, not only making these smaller topics less visible or invisible, but also making these larger amalgamations considerably more nonsensical.
  
## Results
By comparing clusters, looking at snippets of the text documents in the interactive visualizations, and close-reading the text documents by searching for keywords in the aforementioned snippets using my computer's file explorer, I was able to contextualize the topics. Based on this contextualization, I manually labeled and provided a short description of each topic.
  
To view the interactive figures, you can ctrl + click on the links below, then right-click the file name at the top and click "Open in Integrated Browser"  
  
[Reddit documents visualization (interactive)](.\output\figures\reddit_documents.html)  
[X documents visualization (interactive)](.\output\figures\twitter_documents.html)  
[LinkedIn documents visualization (interactive)](.\output\figures\linkedin_documents.html)  
  
**Reddit**  
![Reddit documents visualization (static)](.\output\figures\reddit_documents.png) 
*Reddit documents visualization (static)*
    
| Topic nr. | File count | BERTopic label | Alternative label | Topic words |  
| --- | --- | --- | --- | --- |  
| -1 | 42 | members_counseling_care_relationship | outliers/noise | 'members', 'counseling', 'care', 'relationship', 'immediate', 'demand', 'access', 'read', 'treatment', 'member' |  
| 0 | 22 | insurance_resources_affordable_looking | resources | 'insurance', 'resources', 'affordable', 'looking', 'afford', 'income', 'services', 'info', 'area', 'tried' |  
|1 | 16 | medication_shared_medications_horrible | experiences and advice | 'medication', 'shared', 'medications', 'horrible', 'quickly', 'continue', 'check', 'effects', 'housing', 'doing' |  
| 2 | 14 | sick_days_phd_leave | work and education | 'sick', 'days', 'phd', 'leave', 'taken', 'year', 'stop', 'feeling', 'taking', 'day' |
| 3 | 14 | friend_child_crisis_services | helping a loved one | 'friend', 'child', 'crisis', 'services', 'families', 'suicidal', 'family', 'program', 'severe', 'appreciate' |  
| 4 | 12 | character_player_characters_fun | entertainment | 'character', 'player', 'characters', 'fun', 'control', 'dead', 'weight', 'eyes', 'healthcare', 'playing' |  
| 5 | 11 | game_playing_character_campaign | games | 'game', 'playing', 'character', 'campaign', 'player', 'players', 'session', 'play', 'dm', 'research' |  
| 6 | 10 | tech_career_licensed_projects | careers in mental health | 'tech', 'career', 'licensed', 'projects', 'science', 'field', 'working', 'understand', 'psych', 'grad' |  
| 7 | 10 | private_practice_cmh_paying | mental health systems | 'private', 'practice', 'cmh', 'paying', 'clients', 'community', 'unless', 'pay', 'therapists', 'staff' |  
| 8 | 10 | fantasy_writing_characters_series | literature and fiction | 'fantasy', 'writing', 'characters', 'series', 'reading', 'representation', 'real', 'theory', 'haven', 'problems' |  
| 9 | 9 | concept_illness_environment_ability | defining mental health | 'concept', 'illness', 'environment', 'ability', 'include', 'happy', 'exactly', 'mean', 'individual', 'mentally' |  
| 10 | 8 | inpatient_facility_facilities_recommendations | local facilities | 'inpatient', 'facility', 'facilities', 'recommendations', 'phone', 'considering', 'denver', 'highly', 'avoid', 'outside' |
| 11 | 7 | doctor_therapy_discussion_aa | therapy | 'doctor', 'therapy', 'discussion', 'aa', 'insight', 'chance', 'lost', 'normal', 'hell', 'helps' |  
| 12 | 7 | loneliness_connect_negative_periods | loneliness | 'loneliness', 'connect', 'negative', 'periods', 'felt', 'small', 'friends', 'thoughts', 'hope', 'connections' |  
| 13 | 7 | ai_class_school_students | students | 'ai', 'class', 'school', 'students', 'video', 'cut', 'studying', 'weren', 'student', 'sent' |  
| 14 | 7 | performance_results_running_motivation | exercise | 'performance', 'results', 'running', 'motivation', 'study', 'benefits', 'positive', 'exercise', 'brain', 'stress' |    
| 15 | 7 | men_awareness_month_suffer | men's mental health | 'men', 'awareness', 'month', 'suffer', 'reach', 'stand', 'talked', 'remember', 'joy', 'ignored' |  
| 16 | 7 | minutes_client_left_company | career struggles | 'minutes', 'client', 'left', 'company', 'stress', 'got', 'crisis', 'worked', 'large', 'center' |  
  
The topics on Reddit are typified by widely spread and relatively distinct clusters, signifying high variation amongst topics. Topic 0, being the topic with the largest number of documents, consists of posts both asking for and providing mental health resources, including mostly healthcare providers, but also podcasts and apps. Topic 1 involves the sharing of experiences and advice concerning mental health, often combining the user's own experiences with a question. Topic 2 includes discussion of how work or education impact mental health, questions on how to balance work and mental health, and questions about or admitting to taking sick days for mental health. In topic 3, users share their experiences with and concerns about a loved one's mental health, often a friend or family member, as is also visible in the topic words "friend", "child", "family", and "families". In topic 4, mental health is discussed in relation to various forms of entertainment, such as games and fictional characters, but also celebrities. The posts range from the impact of forms of entertainment on mental health to celebrities speaking out about mental health and how mental health can affect gameplay. Topic 5, which is closely related to topic 4, discusses games specifically, namely RPG games like Dungeons and Dragons. As seen in the topic words, the posts contain abbreviations like "dm", which stands for Dungeon Master. Topic 6 represents posts that discuss careers in mental health, including requests for advice about what to do after graduation and switching careers, as well as experiences with working in mental health care. Topic 7 includes discussions about mental health care systems, namely consisting of opinions on and experiences with community mental health, or "cmh" as seen in the topic words, and private mental health care. Topic 8 is closely related to topics 4 and 5 and represents posts about books and writing in the context of mental health, both fictional and non-fictional. Posts in topic 9 discuss the definition, measurement, and classification of mental health and mental illness. Topic 10 is closely related to topic 0 and represents posts about local mental health facilities. These posts are typically uploaded to subreddits that represent specific states or regions. Topic 11 shares similarities with topic 1, as it largely contains posts asking for or sharing experiences with therapy, such as how to seek help or why people chose therapy. Topic 12 concerns posts discussing loneliness and isolation either as a consequence or the cause of mental health problems. Topic 13 is shown on the document representation map as a tight cluster and represents posts of and about students. The posts discuss how students struggle with mental health as well as complaints by teachers about their students using their mental health as an excuse. Topic 14 represents posts that discuss sports, including pilates, running, and Jiu-Jitsu. The posts mainly discuss the positive impact of sports on mental health, which is visible in topic words like "benefits" and "positive". Topic 15 is shown as quite a dense and isolated cluster, and it stands for Men's Mental Health Awareness Month. In the posts corresponding to this topic, men are encouraged to support each other and "reach out to the boyz for help", as well as mentioning losses and inspirational figures. The last Reddit topic, topic 16, concerns posts about users struggling with their career, either in mental health care or otherwise. Users speak of burnouts, high pressure at work, and quitting their job.  
  
Amongst all Reddit topics, asking questions, sharing personal experiences, and addressing niche themes or topics such as specific demographics, geographical locations, or hobby-related themes in relation to mental health are the most prevalent recurring practices. Posts largely contain informal language and, depending on the topic, abbreviations like "dm" and "cmh". Some posts also contain slang words or alternatively spelled words such as "boyz", as well as emojis. URLs are more rare in Reddit posts about mental health and hashtags are not supported on Reddit.  
  
**X**  
![X documents visualization (static)](.\output\figures\twitter_documents.png)  
*X documents visualization (static)*
  
| Topic nr. | File count | BERTopic label | Alternative label | Topic words |  
| --- | --- | --- | --- | --- |  
| -1 | 55 | conversations_provide_proud_speak | outliers/noise | 'conversations', 'provide', 'proud', 'speak', 'public', 'professionals', 'supporting', 'week', 'department', 'issues' |  
| 0 | 17 | matter_school_schools_action | communities (MHAM) | 'matter', 'school', 'schools', 'action', 'events', 'black', 'students', 'awareness', 'communities', 'children' |  
| 1 | 15 | journey_mham2026_person_create | measures (MHAM) | 'journey', 'mham2026', 'person', 'create', '25', 'samhsa', 'behavioral', 'community', 'share', 'confidential' |  
| 2 | 15 | guide_samhsa_county_symptoms | resources (MHAM) | 'guide', 'samhsa', 'county', 'symptoms', 'use', 'mentalhealthmonth', 'disorder', 'tools', 'treatment', 'know' |  
| 3 | 12 | nyc_yorkers_new_real | New York | 'nyc', 'yorkers', 'new', 'real', 'state', 'access', 'live', 'chat', 'substance', 'use' |  
| 4 | 12 | research_country_local_including | local resources | 'research', 'country', 'local', 'including', 'read', 'condition', 'act', 'communities', 'bit', 'calling' |  
| 5 | 11 | women_seek_problems_tips | men and women | 'women', 'seek', 'problems', 'tips', 'challenges', 'face', 'bit', 'matters', 'vital', 'understand' |  
| 6 | 11 | self_explore_barriers_online | veterans | 'self', 'explore', 'barriers', 'online', 'improve', 'tools', 'reach', 'conditions', 'different', 'judgment' |  
| 7 | 9 | practice_moment_make_mind | practices and youth | 'practice', 'moment', 'make', 'mind', 'wellbeing', 'young', 'children', 'selfcare', 'reflect', 'sharing' |  
| 8 | 8 | reminds_watch_tips_way | reassurance | 'reminds', 'watch', 'tips', 'way', 'understanding', 'building', 'taking', 'visit', 'conditions', 'mentalhealthawarenessmonth' |  
| 9 | 7 | stigma_week_crucial_fostering | representation and stigma | 'stigma', 'week', 'crucial', 'fostering', 'attend', 'job', 'group', 'opening', 'ow', 'impact' |  
| 10 | 7 | sites_national_24_experience | maternal mental health | 'sites', 'national', '24', 'experience', 'women', 'confidential', 'challenges', 'program', 'vital', 'strong' |  
| 11 | 7 | suicide_crisis_prevention_talk | suicide prevention | 'suicide', 'crisis', 'prevention', 'talk', 'struggling', 'chat', 'episode', 'thoughts', 'abuse', 'substance' |  
| 12 | 7 | link_apply_fostering_based | promotional | 'link', 'apply', 'fostering', 'based', 'provides', 'response', 'sharing', 'tinyurl', 'silence', 'practice' |  
| 13 | 7 | discussion_ages_development_crucial | projects and development | 'discussion', 'ages', 'development', 'crucial', 'want', 'making', 'science', 'priority', 'research', '10' |  
| 14 | 7 | mind_science_disorders_body | science | 'mind', 'science', 'disorders', 'body', 'real', 'key', 'affects', 'check', 'com', 'social' |  
| 15 | 7 | day_worldmentalhealthday_world_let | days of recognition | 'day', 'worldmentalhealthday', 'world', 'let', 'prioritize', 'matters', 'development', 'break', 'resilience', 'navigate' |  
| 16 | 6 | means_experiencing_insurance_link | Pennsylvania | 'means', 'experiencing', 'insurance', 'link', 'behavioral', 'physical', 'barriers', 'way', 'reach', 'anxiety' |  

X shows a combination of isolated and distinct clusters as well as widely dispersed and overlapping clusters, signifying both distinct topics and topics that are similar to other topics or relatively homogeneous. Topic 0 is a dense, isolated cluster and represents communities in the context of Mental Health Awareness Month. These communities include both geographical communities, such as Minnesota and Tennessee, and demographic communities like Black students. Posts include local events and resources, as well as hashtags like #MHAM and #MentalHealthMatters. Topic 1 shows as a more dispersed cluster and stands for measures taken by authorities and organizations to improve mental health care in the context of Mental Health Awareness Month, the latter which is visible in the topic word "mham2026". These measures include bills, resources, and toolkits. Topic 2, although a relatively distinct cluster, shares similarities with topic 1 in that the posts in this cluster address resources, recognised by topic words like "guide" and "tools", in the context of Mental Health Awareness Month, as becomes apparent by the topic word "mentalhealthmonth". Examples of these resources are the suicide prevention hotline and infographics. Both topics 1 and 2 include "samhsa", which is an American mental health agency. Topic 3 specifically includes posts about New York, namely about local resources and governmental organizations. Topic 4 lies close to topic 3 and represents mental health resources in general, including information about local resources and measures for increased access to resources. One topic word that stands out is "bit", which is part of a shortened bit.ly URL. Topic 5 concerns posts about men's and women's mental health, such as gender-specific mental health support or encouraging each gender to seek help. Some hashtags include #InternationalWomensDay and #MensHealthMonth. Although this isn't immediately apparent from the topic words alone, topic 6 is centered on veterans' mental health. Posts mention resources for veterans, the US Department of Veteran Affairs or "VA" and the hashtag #VAMentalHealthSupport. Topic 7 is less clear as it mainly concerns practices to cope with mental health struggles and improve mental health, but also includes a relevant number of posts about youth and children. Topic 8 revolves around reassurance and represents posts that contain sentences like "you are not alone", posts that debunk misunderstandings about mental health, and posts that encourage users to seek support. Topic 9 is about representation and stigma, focusing mainly on destigmatization and specific demographics like LGBTQ+ people and students, with one post tagging multiple X accounts of local authorities. Topic 10 is shown on the map as a very dense and isolated cluster and represents maternal mental health. Posts include maternal and postpartum resources, maternal depression hotlines, and hashtags like #MMHWeek and #MaternalMHMatters. What stands out is the "24" in the topic words, which stands for resources that are available 24/7. Topic 11 is about suicide prevention, which is clearly visible in the topic words. Posts in this topic primarily provide resources for suicide prevention such as hotlines. Topic 12 includes posts that promote external sources, for example by encouraging users to apply for an art exhibition via a link. The prevalence of links in this topic is also shown in the topic word "tinyurl". Topic 13 stands for projects and development and includes posts that discuss funding of research and projects, mental health conferences, and renewal of mental health bills. Topic 14 is closely related to topic 13 and revolves around the scientific aspects of mental health, including research and neuroscience. The posts in topic 15 address different days of recognition with regard to mental health and largely rely on hashtags like #MentalHealthAction, #WorldMentalHealthDay, and #InternationalDayOfPlay. The last topic, topic 16, similarly to topic 3 revolves around a specific state, in this case Pennsylvania. Posts include local resources and links to governmental websites.  
   
Overall, posts on X largely contain links to external sources and hashtags. Posts often refer to an external page as a source for more information about the topic introduced in the post. Many posts across different topics refer to Mental Health Awareness Month and include corresponding hashtags. Some posts tag other X accounts, namely organizations and authorities. In general, posts are largely uploaded by mental health care organizations, governmental organizations, local authorities, and NGOs. Looking at the text documents, a relevant number of posts includes emojis and abbreviations of states or organizations.  
  
**LinkedIn**  
![LinkedIn documents visualization (static)](.\output\figures\linkedin_documents.png)  
 *LinkedIn documents visualization (static)*
   
| Topic nr. | File count | BERTopic label | Alternative label | Topic words |  
| --- | --- | --- | --- | --- |   
| -1 | 69 | medication_psychiatric_like_use | outliers/noise | 'medication', 'psychiatric', 'like', 'use', 'brain', 'conversation', 'behavioral', 'group', 'family', 'resources' |  
| 0 | 24 | digital_data_article_media | technology | 'digital', 'data', 'article', 'media', 'clinical', 'effective', 'insights', 'innovation', 'content', 'lived' |  
| 1 | 13 | planning_review_interventions_severe | treatment and prevention | 'planning', 'review', 'interventions', 'severe', 'advance', 'treatments', 'global', 'change', 'evidence', 'countries' |  
| 2 | 13 | early_young_youth_children | youth | 'early', 'young', 'youth', 'children', 'begin', 'schools', 'california', 'peer', 'concerns', '25' |  
| 3 | 10 | month_environments_reminder_supported | mental health awareness month | 'month', 'environments', 'reminder', 'supported', 'able', 'awareness', 'performance', 'reflects', 'ongoing', 'conversations' |  
| 4 | 10 | kids_activities_hosted_events | gratitude | 'kids', 'activities', 'hosted', 'events', 'families', 'child', 'grateful', 'day', 'walk', 'supported' |  
| 5 | 10 | city_office_law_director | authorities | 'city', 'office', 'law', 'director', 'individuals', 'provides', 'wellness', 'york', 'community', 'programs' |  
| 6 | 9 | employees_workplace_report_financial | workplace |  'employees', 'workplace', 'report', 'financial', 'asking', 'burnout', 'stress', 'believe', 'cycle', 'claims' |  
| 7 | 8 | board_safety_settings_carers | safety | 'board', 'safety', 'settings', 'carers', 'service', 'rights', 'informed', 'model', 'blog', 'grounded' |  
| 8 | 7 | student_counseling_california_higher | education | 'student', 'counseling', 'california', 'higher', 'case', 'year', 'continues', 'institutions', 'college', 'education' |  
| 9 | 7 | 988_disorder_24_division | support | '988', 'disorder', '24', 'division', 'common', 'develop', 'life', 'session', 'suicide', 'come' |  
| 10 | 7 | insurance_women_sustained_safe | maternal mental health | 'insurance', 'women', 'sustained', 'safe', 'engagement', 'symptoms', 'healthy', 'does', 'embedded', 'coverage' |  
| 11 | 7 | research_webinar_ireland_looking | recruitment and collaboration | 'research', 'webinar', 'ireland', 'looking', 'sector', 'development', 'implementation', 'lived', 'learning', 'workforce' |  
| 12 | 6 | right_government_pathways_options | action and advancement | 'right', 'government', 'pathways', 'options', 'justice', 'single', '20', 'better', 'invest', 'stability' |  
| 13 | 5 | practice_trained_medicine_performance | sports | 'practice', 'trained', 'medicine', 'performance', 'paper', 'university', 'state', 'professional', 'coaching', 'standard' |  
| 14 | 5 | participation_prevention_analysis_initiative | Europe | 'participation', 'prevention', 'analysis', 'initiative', 'equity', 'investing', 'integrated', 'healthy', 'adolescents', 'mechanisms' |  
| 15 | 5 | stigma_barriers_center_local | stigma and barriers | 'stigma', 'barriers', 'center', 'local', 'primary', 'isolation', 'end', 'times', 'low', 'financial' |  
| 16 | 5 | region_2026_12_april | Africa | 'region', '2026', '12', 'april', 'march', 'wednesday', 'framework', 'meeting', 'tuesday', 'registration' |  

The document representation map for LinkedIn shows that clusters are largely scattered and show much overlap, meaning the topics for LinkedIn are less distinct than, for example, Reddit. Topic 0 is quite broad and contains posts involving technology in relation to mental health, such as AI in health care and digital wellness tools, technology and digital data in mental health research, and hashtags such as #MentalHealth, #AI, and #Innovation. Topic 1 is more difficult to interpret. This topic contains posts about treatment, intervention, and prevention, as well as posts from mental health organizations, governmental organizations, and NGOs about their activities and goals. Topic 2 is more specific, as it centers on youth, which also becomes apparent from the topic words "young", "youth", "children", and "schools". Posts discuss initiatives for high school students, the financial and professional influence of children's mental health on working parents and employers, and investment in youth to support the "future workforce and address rising healthcare costs". Posts also include links to research, company or organizational websites, and promotional messages referring to accomplishments or commodities such as mental health tools. Posts in topic 3 refer to Mental Health Awareness Month and largely include posts of employers and company leaders describing their own role in supporting the mental wellbeing of their employees, including hashtags like #MentalHealthAwarenessMonth and #Wellbeing. In the posts in topic 4, LinkedIn users express their gratitude to partners, mental health care staff, and attendees of events. Topic 5 consists of posts by and about authorities, such as health and police departments. Posts mention leadership and community wellbeing, as well as a job description, a press release, and hashtags like #MentalHealthAwarenessMonth, #CommunityMentalHealth, #CommunityWellness, and #CountyMentalHealth. Topic 6 contains posts that directly relate mental health to the workplace in terms of stress, burnout, and benefits for companies of investing in employee mental health. Topic 7 concerns safety, primarily in the context of patient safety and harm reduction in mental health care, illustrated by hashtags such as #PatientSafety, #MentalHealthPrinciples, and #MentalHealthAwarenessWeek, and accompanied by links to articles and blog posts. Topic 8 is about education, such as the training of new clinicians, student wellbeing, and student counseling. Some hashtags include #StudentSuccess, #CommunityColleges, and #StudentWellbeing. Topic 9 is somewhat more ambiguous than the topic words suggest and consists of posts discussing multiple forms of support, such as crisis hotlines, encouragement of discussion, and trainings to support others. Additionally, the hashtags #MentalHealthAwarenessWeek #MHAW2026 occur in this topic as well. Topic 10 represents maternal mental health and posts discuss pregnant and postpartum patients, miscarriage, and stillbirth, and include references to toolkits, webinars, screening tools, consultation, and the results from a user's own study about women's mental health. Topic 11 includes both recruitment and partnership with regard to mental health, with posts offering job opportunities, webinars about traineeships and partnership with registration links, mentioning collaborations with other users and organizations, and containing hashtags like #ResearchJobs and #AcademicJobs. Topic 12 is hard to define and can best be described as actions and advancements. Posts mention "progress and milestones" in neuroscience, mental health action plans, and calls for political action. Topic 13 is a very small, very dense cluster, representing sports in relation to mental health, specifically sport psychology, mental health sponsorships and endorsements in sport, mental health services for athletes, and a post promoting the user's own study about mental health symptoms in professional soccer players in which the co-authors are tagged. Topic 14 represents posts about Europe which mention programmes for mental health professionals across Europe, European mental health organizations, and hashtags such as #EU4Health and #HealthUnion. Posts in topic 15 address stigma and barriers with regard to mental health and include a campaign website and an academic publication about the importance of anti-stigma interventions. The very last topic, topic 16, focuses on Africa and includes posts about an intercountry meeting, a webinar on Mental Health in the African Region, and a leadership programme for strengthening mental health systems in Africa.
  
While performing close analysis on the text documents with the LinkedIn posts, I noticed the general use of formal language and the occurrence of complicated terms like "austerity", "non-adversarial", and "voluminous". Additionally, posts are often structured as separate paragraphs, sometimes with the use of emojis as bulletpoints or to illustrate the message or function of the text. Multiple posts, especially posts that mention collaborations, contain names of other users and organizations. The hashtag #MentalHealthAwarenessMonth was, similarly to X, used throughout multiple topics. Many posts refer to external sources, some of the most prevalent ones being research papers, articles, webinars, and information pages of organizational websites. Overall, users and organizations often referred to themselves and their own activities, roles, work, and accomplishments in their posts in relation to mental health.
  
## AI Disclosure Statement  
During the preparation of this work, the author used GPT-5.5 for **Software**, which includes explaining traceback calls, suggesting improvements, identifying compatibility problems and syntax errors, identifying the correct HTML elements for the parsers, and setting up a basic structure for the scrapers. Additionally, the author used GPT-5.5 for **Formal Analysis** for the topic modelling, including suggestions for parameter and model adjustments. No GenAI tools were used for generating any of the textual components of this research. All AI-generated or AI-assisted content was checked, edited, and approved by the author, who remains responsible for the accuracy and integrity of the work. 

Please see the appendix of the research report for the full AI Disclosure Statement.
  
## References  
Grootendorst, Maarten. 2022. “BERTopic: Neural Topic Modeling with a Class-Based TF-IDF Procedure.” arXiv preprint arXiv:2203.05794. https://doi.org/10.48550/arXiv.2203.05794. 
  
Microsoft. 2026. *Playwright*. Version 1.60.0. Python library. https://playwright.dev/. 

Plotly. 2026. *Plotly*. Version 6.8.0. Python library. https://plotly.com/.

Richardson, Leonard. 2025. *Beautiful Soup*. Version 4.14.3. Python library. https://www.crummy.com/software/BeautifulSoup/.  

Solís, Lorenzo. 2023. “Copy All URLs (Free) - Chrome Web Store.” https://chromewebstore.google.com/detail/copy-all-urls-free/pnbocjclllbkfkkchadljokjclnpakia.  
  
