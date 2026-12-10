"""Public API for fetched-headline news briefings."""
from .briefing import DISCLAIMER, build_daily_briefing
from .config import BriefingConfig
from .feeds import collect_news
from .gemini_client import GeminiError
from .models import AssetContext, IndexContext, NewsItem

__all__ = ["BriefingConfig", "AssetContext", "IndexContext", "NewsItem", "collect_news",
           "build_daily_briefing", "GeminiError", "DISCLAIMER"]
