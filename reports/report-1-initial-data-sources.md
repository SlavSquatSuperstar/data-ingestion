# Initial Data Sources

Author: Eric Weng
Date: December 4, 2026

## Methodology

I looked at several online marketplace and media review websites that are accessible in my current location (China). I evaluated each of the site's suitability based on the following criteria:
- Navigability of site
- Availability of reviews
- Rating scale
- Scraping protection (besides login)
- Additional comments

To judge scraping protection, I first viewed a page with reviews with my browser, then checked the response of a simple script sending a GET request to that URL with a common browser user agent.

## Results

I ranked the best to worst sources as Rotten Tomatoes, Metacritic, IGN, Amazon, IMDB, eBay, and Best Buy. All sources except Rotten Tomatoes returned a 503 or 403 status code when scraping without a user agent. With a user agent, Rotten Tomatoes, Metacritic, and IGN received functional pages. Once I implement more advanced scraping protection countermeasures, I hope to be able to access most if not all of these sites.

## Detailed Evaluations

### Amazon (https://www.amazon.com/)
- Navigability: Products/categories available from homepage, search, and in related
- Availability: Must sign in for ratings, AI summary publicly available
- Scale: Out of 5 stars
- Protections: Scraper received captcha

### Best Buy (https://www.bestbuy.com/)
- Navigability: Products/categories available from homepage, search, and in related
- Availability: User ratings and AI summary publicly available
- Scale: Out of 5 stars
- Protections: Scraper timed out

### eBay (https://www.ebay.com/)
- Navigability: Products/categories available from homepage, search, and in related
- User ratings publicly available
- Scale: Positive, neutral, or negative
- Protections: Frequent captchas and JS challenges; scraper received 403 or error page
- Additional: Reviews have approximate dates (ex. x months ago)

### IGN (https://www.ign.com/reviews)
- Navigability: Media available from homepage, search, and in related
- Availability: Featured ratings publicly available, must sign in for rest
- Rating scale: Out of 10 stars with histogram
- Protection: None
- Reviews have full timestamps

### IMDb (https://www.imdb.com/)
- Navigability: Media available from homepage, search, and in related
- Availability: Only one summary per work of media
- Rating scale: Out of 10
- Protection: Scraper received 202
- Additional: Site is riddled with ads for same-site content

### Metacritic (https://www.metacritic.com/)
- Navigability: Media available from homepage, search, and in related
- Availability: Consensus reviews and individual reviews publicly available
- Rating scale: Aggregated critic and audience ratings out of 100%, individual critic ratings are variable, individual audience ratings are out of 5 stars
- Protection: None
- Additional: Reviews have dates

### Rotten Tomatoes (https://www.rottentomatoes.com/)
- Navigability: Media available from homepage, search, and in related
- Availability: Featured reviews publicly available, all scores available via hyperlink
- Rating scale: Critic scores out of 100, user scores out of 10
- Protection: None
- Additional: Reviews have dates; "All Reviews" page does not always load reviews

