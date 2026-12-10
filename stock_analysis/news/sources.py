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
    Feed("fed", "Federal Reserve", "https://www.federalreserve.gov/feeds/press_all.xml", "official"),
    Feed("rbi", "Reserve Bank of India", "https://www.rbi.org.in/pressreleases_rss.xml", "official", "UTC"),
    Feed("sebi", "SEBI", "https://www.sebi.gov.in/sebirss.xml", "official"),
    Feed("et_markets", "The Economic Times", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", "publisher"),
    Feed("et_banking", "ET Banking", "https://economictimes.indiatimes.com/industry/banking/finance/rssfeeds/13358259.cms", "publisher"),
    Feed("mint_markets", "Mint", "https://www.livemint.com/rss/markets", "publisher"),
    Feed("hbl_markets", "BusinessLine", "https://www.thehindubusinessline.com/markets/feeder/default.rss", "publisher"),
    Feed("gn_in_biz", "Google News India Business", "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-IN&gl=IN&ceid=IN:en", "publisher", "UTC"),
    Feed("bbc_business", "BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", "publisher", "UTC"),
    Feed("bbc_world", "BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml", "publisher", "UTC"),
    Feed("cnbc_world", "CNBC World", "https://www.cnbc.com/id/100727362/device/rss/rss.html", "publisher", "UTC"),
)
GOOGLE_NEWS_SEARCH_RSS = "https://news.google.com/rss/search"
GDELT_DOC_API = "https://api.gdeltproject.org/api/v2/doc/doc"
