# App Store APIs

Author: Eric Weng

Date: December 23, 2026

## Sources

Steam

- Source: [Steam Web API](https://partner.steamgames.com/doc/webapi/IUserReviewsService)
- Code: [steam_api_get_user_reviews_2.py](../src/steam_api_get_user_reviews_2.py)

Apple App Store

- Sources: [iTunes RSS Feed](https://www.replyargus.com/blog/app-store-reviews-rss-feed) (for fetching reviews)
  and [RSS Builder](https://rss.marketingtools.apple.com/) (for fetching app IDs):
- Code: [apple_rss_get_user_reviews.py](../src/apple_rss_get_user_reviews.py)

Google Play

- Sources: [google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (for scraping reviews)
  and [gplay-scraper](https://github.com/Mohammedcha/gplay-scraper) (for scraping app IDs):
- Code: [google_scraper_get_user_reviews_1.py](../src/google_scraper_get_user_reviews_1.py) and [google_scraper_get_apps.py](../src/google_scraper_get_apps.py)

## Comparison of Metadata

| Field         | Steam  | Apple    | Google    |
|---------------|--------|----------|-----------|
| App ID        | Yes    | Yes      | Yes       |
| Review ID     | Yes    | Yes      | Yes       |
| User ID       | Yes    | Yes      | Name only |
| Timestamp     | Yes    | Yes      | Yes       |
| Review Title  | No     | Yes      | No        |
| Review Text   | Yes    | Yes      | Yes       |
| Review Rating | Binary | Out of 5 | Out of 5  |

## Usability

| Attribute          | Steam             | Apple           | Google                              |
|--------------------|-------------------|-----------------|-------------------------------------|
| Max Page Length    | 100               | 50              | 200                                |
| Max Pages          | Within date range | 10              | Unlimited                           |
| Sorting            | Recent, helpful   | Recent, helpful | Recent, helpful, rating             |
| Filtering          | Language          | Country         | Language, country, rating           |
| Has Documentation  | Yes               | No              | Yes                                 |
| Can Query App IDs | Entire catalog    | Top charts      | Keyword search, related, top charts |
| Uses HTML Scraping | No                | No              | Yes                                 |

## Recommendation

All three sources return comparable metadata highly relevant to sentiment analysis. Steam and Google reviews both have language fields. Apple reviews also have a title field.

The weakest review source is Apple due to its low volume. The RSS endpoint is limited to 500 total reviews per app. However, I was only able to get 100 reviews while testing with a script. Moreover, the top charts RSS feed is limited to 100 apps, and there are no up-to-date libraries that can also scrape IDs. Strangely, the reviews endpoint is also undocumented, meaning Apple could possibly disable it one day.

Overall, I recommend the Google Play Store as our project data source. Compared to Steam, Google has a much larger, broader catalog (>3M apps) and thus the higher accessible review volume of all three sources. There are multiple feature-rich and maintained scraping libraries that handle syntax and reliability. While the scraping library is an unofficial API, it implements rate-limiting to respect terms of use. My chosen Python library also has functions to freely scrape app IDs (while Steam requires a key). Thus, we can pick a few starting seeds and crawl the Play Store using further searches.