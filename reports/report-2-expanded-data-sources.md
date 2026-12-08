# Expanded Data Sources

Author: Eric Weng
Date: December 4, 2026

## Introduction

The overall goal of my project is to create a data ingestion pipeline to help businesses understand customer sentiment. User reviews will be used to evaluate the quality of products and services and identify common complaints and areas for improvement. Previously, I experimented with HTML scraping of user reviews on e-commerce and media review websites. A recurrent problem I encountered was anti-scraping protections, which would prompt a response 4xx/5xx when I sent a request through a Python script. I also decided to expand my exploration of sources beyond these categories and look for publicly available APIs or datasets. In this report, I outline my criteria for finding a high-quality source that is accessible and relevant. I then identify one candidate API and dataset suitable for use in the proof-of-concept pipeline.

## Background

### Anatomy of a Review

A public review usually consists of a score, comment, and metadata. The score is most often polar (positive/negative) or numerical (stars, percentage). The comment is the textual portion of the review. The metadata includes a timestamp, the reviewer's information (name, location, number of reviews written), and reactions (other user's likes or replies). Metadata is useful for filtering out helpful and more recent reviews. For example, reviews with many likes would indicate that other users share the reviewer's sentiment. Also, an experienced review is likely to write more descriptive and subjective reviews. In short, the more metadata a source contains, the more suitable it may be for sentiment analysis.

### Data Acquisition Challenges

Nearly all websites have terms of usage that prohibit scraping and defenses against automated requests. Since I prefer to follow the law, I will avoid direct HTML scraping. Some websites have APIs that return raw data in JSON or some other stable, structured format. Unfortunately, most of these APIs require paid subscriptions or have heavy restrictions on data caching. As a lone individual who plans to store plenty of data long-term, I found such APIs unsustainable. Additionally, anyone wishing to run my demo program would need to register and enter their own API key. My other option is open-source datasets published by academic researchers. The advantage is that these datasets are large (over 1 GB in many cases) and have already been collected; the disadvantage is that they are stale (pre-2000 in some cases) and have much of their metadata stripped.

## Exploration

### Methodology

I set out to find one reliable API and dataset to use as a source. I first brainstormed a list of domains and websites with the help of an LLM chatbot. The two top domains I considered were service reviews (Trustpilot, TripAdvsior, Yelp) and software stores (Apple, Google Play, Microsoft). I found the former to have broader applicability since reviews could be of any provider—restaurants, hotels, and car rentals, to name a few. Software stores, like the entertainment platforms I reviewed earlier, had narrower applicability but were otherwise similar. Both categories tended to have many metadata fields and excellent (but often paid) APIs.

To find a dataset, I searched the internet for datasets of user reviews with metadata. I found several datasets on GitHub, HuggingFace, and Kaggle. However, these sets were small and had few metadata fields. University-hosted datasets were larger and more detailed, but some of these were unmaintained or used uncommon formats.

### Results

My two final candidates were the [Steam user reviews](https://partner.steamgames.com/doc/webapi/IUserReviewsService) API and [UC San Diego Amazon reviews](https://amazon-reviews-2023.github.io/) dataset. The Steam API is a free, public, unauthenticated REST API that returns JSON data for a specific game. User reviews consist of a binary score and text comment. More importantly, the API returns metadata about the user's past reviews, their playtime at review and in total, and other user upvotes. While I recognize the Steam API is limited to just video games, I argue that its metadata is valuable in judging the quality of reviews. In the context of reviewing, a game's price, mechanics, and balance are analogous to an Amazon product's price, features, and build quality. Other metadata would suggest whether the user refunded the game or changed their opinion after an update. I would also claim that Steam users are more likely to be knowledgeable about and invested in video games. Could the same be said of the average Amazon buyer looking for a daily water bottle?

The Amazon reviews dataset contains reviews dating from 1996 to 2023, organized by product category, in JSON. The reviews contain the user's ID, a rating out of five stars, a title, the text, purchase verification, and upvote count. The dataset also contains item metadata, such as name, number of reviews, average reviews, and bought-together items. With respect to review volume, relevance to NLP, and breadth of products, this dataset is superior to even many websites. However, the lack of documentation on how the reviews were collected means the set relies on the authors to maintain it over time.

### Practical Tests

TODO

## Conclusion

In my research, I selected the Steam reviews API and Amazon reviews dataset as potential project sources. While game reviews on Steam are limited in scope, I make the case that would provide analysts experience with gathering from REST APIs and extracting user sentiment. My second candidate, the Amazon dataset, is static but also stable. Both sources contain plenty of metadata that essentially leverage user interactions to filter for helpful reviews. However, proprietary APIs may still be attractive to commercial enterprises once the minimum-viable-product infrastructure is already set up. Therefore, I must remember to keep my program source-agnostic, abstracting away domain, format, and even whether the endpoint is an API or file.

There may be potential biases to my data sources. First, users who feel more strongly positive or negative are more likely to post. Users could also be incentivized to give reviews that are possibly dishonest. Lastly, users reviews are subjective and their scales (binary, numerical) vary between source and reviewer
