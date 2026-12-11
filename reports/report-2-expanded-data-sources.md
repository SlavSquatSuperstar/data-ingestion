# Expanded Data Sources

Author: Eric Weng
Date: December 11, 2026

## Introduction

The overall goal of my project is to create a data ingestion pipeline to help businesses understand customer sentiment. User reviews will be used to evaluate the quality of products and services and identify common complaints and areas for improvement. Previously, I experimented with HTML scraping of user reviews on e-commerce and media review websites. A recurrent problem I encountered was anti-scraping protections, which would prompt a  4xx/5xx response when I sent a request through a Python script. I also decided to expand my exploration of sources beyond these categories and look for publicly available APIs or datasets. In this report, I outline my criteria for finding a high-quality source that is accessible and relevant. I then identify one candidate API and dataset suitable for use in the proof-of-concept pipeline.

## Background

### Anatomy of a Review

A public review usually consists of a score, comment, and metadata. The score is typically polar (positive/negative) or numerical (stars, percentage). The comment is the textual portion of the review. The metadata includes a timestamp, the reviewer's information (name, location, number of reviews written), and reactions (other user's likes or replies). Metadata is useful for filtering out more helpful and recent reviews from less relevant ones. For example, reviews with many likes would indicate that other users share the reviewer's sentiment. Also, an experienced reviewer would probably tend to write more descriptive and objective reviews. In short, the more metadata a source contains, the more suitable it may be for sentiment analysis.

### Data Acquisition Challenges

Nearly all websites have terms of usage that prohibit scraping and defenses against automated requests. Since I prefer to follow the law, I will avoid direct HTML scraping. Some websites have APIs that return raw data in JSON or some other stable, structured format. Unfortunately, most of these APIs require paid subscriptions or have heavy restrictions on data caching. As a lone individual who plans to store plenty of data long-term, I found such APIs unsustainable for testing. Additionally, anyone wishing to run my demo program would need to register and enter their own API key. My other option is open datasets published by academic researchers. The advantage is that these datasets are large (over 1 GB in many cases) and have already been collected; the disadvantage is that they are stale (pre-2000 in some cases) and have much of their metadata stripped.

## Exploration

### Web API

To find a usable web API, I first brainstormed a list of domains and websites with the help of an LLM chatbot. The two top domains I considered were service reviews (Trustpilot, TripAdvsior, Yelp) and software stores (Apple, Google Play, Microsoft). I found the former to have broader applicability since reviews could be of any provider—restaurants, hotels, and car rentals, to name a few. Software stores, like the entertainment platforms I reviewed earlier, had narrower applicability but were otherwise similar. Both categories tended to have many metadata fields and excellent (but often paid) APIs.

In the end, I settled on the [Steam Web API](https://partner.steamgames.com/doc/webapi), a free, public, and (mostly) authenticated REST API with multiple services that return JSON data. Use reviews include a binary rating, text comment, and upvotes. More importantly, reviews contain metadata about the user's past reviews, their playtime at review and in total, and if they refunded the game. While I recognize the Steam Web API is limited to just video games, I argue that its metadata gives valuable insight into user behavior. Consider a review for an Amazon product: its price, features, and build quality are analogous to a game's price, mechanics, and balance. However, Steam's metadata provides a more reliable signal on whether the user refunded the game, stopped playing after leaving a review, or kept playing despite any misgivings. I would also claim that Steam users are more likely to be knowledgeable about and invested in video games. Could the same be said of the average Amazon buyer looking for a daily water bottle?

### Dataset

To find a dataset, I searched the internet for datasets of user reviews with metadata. I found several datasets on GitHub, HuggingFace, and Kaggle. However, these sets were small and had few metadata fields. University-hosted datasets were larger and more detailed, but some of these were unmaintained or used uncommon formats.

I settled on the [UC San Diego Amazon reviews dataset](https://amazon-reviews-2023.github.io/), which contains reviews between 1996–2023 organized by product category, in JSON (technically JSONL). The reviews contain the user's ID, a rating out of five stars, a title, the text, purchase verification, and upvote count. The dataset also contains item metadata, such as name, number of reviews, average reviews, and bought-together items. With respect to review volume, relevance to NLP, and breadth of products, this dataset surpasses even that of many websites with APIs. However, the data is already several years out of date, and updates rely on the authors to maintain it over time. The lack of documentation on how the reviews were collected may also hinder others trying to replicate the set. Nonetheless, I believe that such a high (and completely free) volume of text data should exhibit many patterns and ease the training of complex language models.

## Testing

### Steam API

The Steam Web API can be called using the following base URL format: `https://api.steampowered.com/<interface>/<function>/<version>/?<parameters>`. The IUserReviewsService.GetAppReviews function takes an unsigned integer *appid*. Reviews can be filtered by date, playtime, and hardware and sorted by date or calculated "helpfulness". The response contains a list of review records, structured as follows:
```
{
  "recommendationid": "int",
  "author": {
    "steamid": "string",
    "num_reviews": "int",
    "playtime_forever": "int",
    "playtime_last_two_weeks": "int",
    "playtime_at_review": "int",
    "last_played": "int"
  },
  "language": "string",
  "review": "string",
  "timestamp_created": "int",
  "timestamp_updated": "int",
  "voted_up": "boolean",
  "votes_up": "int",
  "votes_funny": "int",
  "weighted_vote_score": "float",
  "comment_count": "int",
  "received_for_free": "boolean",
  "written_during_early_access": "boolean",
  "refunded": "boolean"
}
```

Steam's web API also contains other authenticated services requiring a key. [Steam Web API keys](https://steamcommunity.com/dev/apikey) are free for all registered Steam users and grant higher rate limits for non-authenticated services. The most commonly cited rate limits are 100,000 requests per day (1 request per ~1 second) with a key and 100 requests per 5 minutes (1 request per 3 seconds) without a key; however the rates do not appear to be officially documented. For example, a list of apps can be accessed through the IStoreService.GetAppList function that includes both IDs and names. While IDs uniquely identify a game, they are non-contiguous and their range frequently has large gaps. Thus, using an authenticated service saves on blind calls made by iterating through all positive integers. Specific details about a game, such as publisher, price, and genre tags can be furthered queried through the unauthenticated (but undocumented) endpoint `https://store.steampowered.com/api/appdetails?appids=<APPID>`.

In **steam_api_gei_apps.py**, I gather a short list of apps and save the cleaned results into a file **apps_first_100.csv**. In **steam_api_get_user_reviews.py**, I fetch the first 100 "helpful" reviews for each of the 100 apps and save the cleaned results to disk. Occasionally, some games did not have reviews, but there were on other data validation issues. During testing, I batched calls whenever possible and waited a few seconds between every call, and did not encounter any rate limits.

### Amazon Dataset

The Amazon dataset is split into multiple product categories. The dataset website also indicates how many records each category contains. For example, the **Magazine_Subscriptions** and **Subscription_Boxes** categories hold relatively few records. Each category has two large .jsonl files, where each JSON record appears on one line. The user reviews file follows the following schema:
```
{
  "rating": "float",
  "title": "string",
  "text": "string",
  "helpful_vote": "int",
  "timestamp": "int",
  "images": "list",
  "verified_purchase": "boolean",
  "parent_asin": "string",
  "user_id": "string"
}
```

The metadata file contains information about items in the category following this schema:
```
{
  "main_category": "string",
  "title": "string",
  "average_rating": "float",
  "rating_number": "int",
  "features": "list",
  "description": "list",
  "price": "float",
  "images": "list",
  "bought_together": "list",
  "store": "string",
  "categories": "list",
  "details": "object",
  "parent_asin": "string"
}
```

In **amazon_reviews.py**, I read the reviews and items from the dataset. The .jsonl files contain many escaped Unicode characters, such as punctuation and double-width emojis. Specifying UTF-8 encoding was trivial in Pandas, though I will need to pay attention to the datatype when designing a future database schema. Additionally, the review text does not store new lines well, escaping them as html `<br />` tags. Replacing them with newline characters may break CSV and console logging, so I leave them be for now. The item metadata file contains nearly the opposite problem—the *features* field is a list a strings, and there is no one-size-fits-all way to combine them without alerting semantics (i.e. new paragraphs, lists). For now, I join the list with `<br>` tags. For some reason, all *price* fields are null in the files I downloaded, despite being documented as a float on the website.

## Conclusion

I set out to find one API and dataset to use as a potential project source. My two final candidates were the Steam Web API and Amazon reviews dataset. While game reviews on Steam are limited in scope, I make the case that they would provide analysts experience with gathering from REST APIs and extracting user sentiment. My second candidate, the Amazon dataset, is static but also stable. Both sources contain plenty of metadata that essentially crowdsource from the users to filter for helpful reviews. However, proprietary APIs may still be attractive to commercial enterprises once the minimum-viable-product infrastructure is already set up. Therefore, I must remember to keep my program source-agnostic, abstracting away domain, format, and even whether the endpoint is an API or file.

There may be potential biases to my data sources. First, users who feel more strongly positive or negative are more likely to post. Users could also be incentivized to give reviews that are possibly dishonest. Lastly, users reviews are subjective and their scales (binary, numerical) vary between source and reviewer. Downstream models could be trained to notice bias patterns in review data.
