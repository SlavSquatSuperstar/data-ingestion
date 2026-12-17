# Paid Data Sources

Author: Eric Weng

Date: December 17, 2026

## Summary

Previously, I explored paid user review APIs for travel sites but dismissed them as they were not testable. I propose the Tripadvisor Terra API for use as a project data source. In my opinion, Terra has broader applicability than the Steam Web API, and offers reasonable volume when considering rate and review limits. Lastly, I mention the Yelp Places API as a fallback, but do not recommend it since it does not return full review text.

## Tripadvisor Terra

[Tripadvisor Terra](https://www.tripadvisor.com/developers) is a paid web API that contains over 8 million locations with over 1 billion combined reviews. The lowest-tier "Discover" plan allows querying full review text from the 3 most recent reviews per location, at around 1 cent per call. Higher-tier plans provide more reviews per location (up to 10), may return owner replies and historical reviews, and are billed with custom contracts. Reviews always return a title, timestamp, rating (1 to 5), trip type (solo, family, etc.). Reviews may also return user information and subratings (service, value, etc.). The documentation also states that the latest photo URLs are returned (these may be directly downloaded with `wget` or a similar utility).

Terra is a REST API (replacing the deprecated TripAdvisor Content API) and is [well-documented](https://docs.terra.tripadvisor.com/reference/), with a full list of parameters and responses shown for each endpoint. There are no Python libraries that wrap the Terra API; however, the documentation provides code snippets for each endpoint. Additionally, the responses return JSON, which is easy to work with in Python.

Useful endpoints for our project include:
- Get location reviews (by location)
- Search locations (by keyword)
- Search nearby locations (by geographic coordinates)
- Get geographic details (by geographic coordinates)

Some example code outlining a possible workflow is available in **tripadvisor_api_examples.py**

## Comparison to Steam Web API

Tripadvisor reviews cover a much broader range of products and services compared to those on Steam. Tripadvisor's catalog is also much larger than Steam's, which contains 600 thousand applications.  Even with the starting plan, the review volume can reach several million querying for just over a month, and new reviews are constantly added to "replace" the old reviews. The categorical ratings are a more granular signal than Steam's simple binary ratings. In my opinion, the subratings, when available, will be great for detailed understanding of user sentiment, as Steam does not list subratings for aspects such as gameplay, graphics, etc. One feature missing from Terra is the number of likes per review. Overall, I would consider Tripadvisor Terra superior to the Steam Web API for downstream use, assuming sufficient funds.

Additionally, the review text on Tripadvisor may contain useful information about the context of the reviewer's experience. For example, reviews for Joe' Pizza in New York City mention whether the reviewer ordered through takeout apps, which day and hours they came, how long they waited, thought the food was authentic Italian cuisine, or wanted to return. In contrast, most Steam users generally have the same experience: ordering a game through an online store, playing it on-demand, and moving on to another game. Additionally, reviews on Steam (e.g. for Team Fortress 2) are more likely to contain memes, nostalgia, or review bombs, as opposed to detailed gameplay analysis.

## Yelp Places API

A less rich alternative to Tripadvisor Terra is the [Yelp Places API](https://business.yelp.com/data/products/places-api/) (formerly called Yelp Fusion). The Yelp Places API has a 30-day free trial with fewer API calls. While subratings are excluded, the rest of the data is roughly comparable to that from Terra . However, the greatest weakness of Yelp's API is that it does not provide full reviews text, even with the best plan. The higher-tier plans return up to 7 review "excerpts" (first 160 characters), which is barely enough for a few sentences in this paragraph and may hinder the extraction of user sentiment.

There is a maintained open-source Python package, [yelpapi](https://github.com/lanl/yelpapi), that wraps the Yelp Places API. However, since the REST API is [well-documented](https://docs.developer.yelp.com/reference) and easy enough to call, I do not believe this upside outweighs the downsides of the lack of full review text.

The most useful endpoints are:
- Get reviews (by business)
- Search businesses (by keyword)
