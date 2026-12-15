"""Feed registry; discovery is optional and not a source of article bodies."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Feed:
    source_id: str
    name: str
    url: str
    kind: str
    naive_tz: str = "IST"


FEEDS = (
    # Markets, central banks, macro, and commodities (including MCX gold & silver)
    Feed("fed", "Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml", "official"),
    Feed("rbi", "Reserve Bank of India", "https://www.rbi.org.in/pressreleases_rss.xml", "official", "UTC"),
    Feed("et_markets", "The Economic Times", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", "publisher"),
    Feed("et_banking", "ET Banking", "https://economictimes.indiatimes.com/industry/banking/finance/rssfeeds/13358259.cms", "publisher"),
    Feed("et_commodities", "ET Commodities", "https://economictimes.indiatimes.com/markets/commodities/rssfeeds/1808152121.cms", "publisher"),
    Feed("mint_markets", "Mint", "https://www.livemint.com/rss/markets", "publisher"),
    Feed("hbl_markets", "BusinessLine", "https://www.thehindubusinessline.com/markets/feeder/default.rss", "publisher"),
    Feed("gn_in_biz", "Google News India Business", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-IN&gl=IN&ceid=IN:en", "publisher", "UTC"),
    Feed("bbc_business", "BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", "publisher", "UTC"),
    Feed("cnbc_world", "CNBC World", "https://www.cnbc.com/id/100727362/device/rss/rss.html", "publisher", "UTC"),
    # India national, policy, economy, and general news
    Feed("the_hindu_india", "The Hindu", "https://www.thehindu.com/news/national/feeder/default.rss", "publisher"),
    Feed("hindustan_times_india", "Hindustan Times", "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml", "publisher"),
    Feed("ndtv_india", "NDTV", "https://feeds.feedburner.com/ndtvnews-india-news", "publisher"),
    Feed("mint_news", "Mint", "https://www.livemint.com/rss/news", "publisher"),
    Feed("et_india", "The Economic Times", "https://economictimes.indiatimes.com/news/india/rssfeeds/81582957.cms", "publisher"),
    Feed("et_economy", "The Economic Times", "https://economictimes.indiatimes.com/news/economy/rssfeeds/1373380680.cms", "publisher"),
    # World news across regions
    Feed("bbc_world", "BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml", "publisher", "UTC"),
    Feed("bbc_news", "BBC News", "https://feeds.bbci.co.uk/news/rss.xml", "publisher", "UTC"),
    Feed("guardian_world", "The Guardian", "https://www.theguardian.com/world/rss", "publisher", "UTC"),
    Feed("the_hindu_world", "The Hindu", "https://www.thehindu.com/news/international/feeder/default.rss", "publisher"),
    Feed("aljazeera_world", "Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", "publisher", "UTC"),
    Feed("france24_world", "France 24", "https://www.france24.com/en/rss", "publisher", "UTC"),
    Feed("dw_world", "DW", "https://rss.dw.com/xml/rss-en-world", "publisher", "UTC"),
    Feed("npr_world", "NPR", "https://feeds.npr.org/1004/rss.xml", "publisher", "UTC"),
    # Technology (Indian and global tech, AI, chips, cybersecurity, startups, sci-tech)
    Feed("mint_technology", "Mint", "https://www.livemint.com/rss/technology", "publisher"),
    Feed("et_tech", "ET Tech", "https://economictimes.indiatimes.com/tech/rssfeeds/13357270.cms", "publisher"),
    Feed("the_hindu_scitech", "The Hindu", "https://www.thehindu.com/sci-tech/technology/feeder/default.rss", "publisher"),
    Feed("bbc_technology", "BBC Technology", "https://feeds.bbci.co.uk/news/technology/rss.xml", "publisher", "UTC"),
    Feed("cnbc_tech", "CNBC Tech", "https://www.cnbc.com/id/19854910/device/rss/rss.html", "publisher", "UTC"),
    Feed("techcrunch", "TechCrunch", "https://techcrunch.com/feed/", "publisher", "UTC"),
    Feed("ars_technica", "Ars Technica", "https://feeds.arstechnica.com/arstechnica/index", "publisher", "UTC"),
    Feed("the_verge", "The Verge", "https://www.theverge.com/rss/index.xml", "publisher", "UTC"),
    Feed("wired", "Wired", "https://www.wired.com/feed/rss", "publisher", "UTC"),
    Feed("inc42", "Inc42", "https://inc42.com/feed/", "publisher"),
)
INDIA_SOURCE_IDS = frozenset({
    "the_hindu_india", "hindustan_times_india", "ndtv_india", "mint_news", "et_india", "et_economy",
})
WORLD_SOURCE_IDS = frozenset({
    "bbc_world", "bbc_news", "guardian_world", "the_hindu_world",
    "aljazeera_world", "france24_world", "dw_world", "npr_world",
})
TECH_SOURCE_IDS = frozenset({
    "mint_technology", "et_tech", "the_hindu_scitech", "bbc_technology",
    "cnbc_tech", "techcrunch", "ars_technica", "the_verge", "wired", "inc42",
})
MARKET_SOURCE_IDS = frozenset({
    "fed", "rbi", "et_markets", "et_banking", "et_commodities",
    "mint_markets", "hbl_markets", "gn_in_biz", "bbc_business", "cnbc_world",
})
GOOGLE_NEWS_SEARCH_RSS = "https://news.google.com/rss/search"
GDELT_DOC_API = "https://api.gdeltproject.org/api/v2/doc/doc"
