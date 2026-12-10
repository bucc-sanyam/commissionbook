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
    Feed("mint_markets", "Mint", "https://www.livemint.com/rss/markets", "publisher"),
    Feed("bs_markets", "Business Standard", "https://www.business-standard.com/rss/markets-106.rss", "publisher"),
    Feed("hbl_markets", "BusinessLine", "https://www.thehindubusinessline.com/markets/feeder/default.rss", "publisher"),
)
GDELT_DOC_API = "https://api.gdeltproject.org/api/v2/doc/doc"
