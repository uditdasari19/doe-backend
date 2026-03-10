from tools.web_search.serp.bing_search import bing_search
from tools.web_search.serp.google_maps import google_maps_search
from tools.web_search.serp.google_reverse_image import google_reverse_image_search
from tools.web_search.serp.google_lens import google_lens_search
from tools.web_search.serp.google_hotels import google_hotels_search
from tools.web_search.serp.google_patents import google_patents_search
from tools.web_search.serp.google_local_services import google_local_services_search
from tools.web_search.serp.google_search import google_search
from tools.web_search.serp.google_scholar import google_scholar_search
from tools.web_search.serp.google_news import google_news_search
from tools.web_search.serp.google_shopping import google_shopping_search
from tools.web_search.serp.ebay_search import ebay_search
from tools.web_search.serp.google_events import google_events_search
from tools.web_search.serp.google_finance import google_finance_search
from tools.web_search.serp.google_flights import google_flights_search
from tools.web_search.serp.google_food import google_food_search
from tools.web_search.serp.google_jobs import google_jobs_search
from tools.web_search.serp.google_playstore import google_playstore_search
from tools.web_search.serp.google_product import google_product_search
from tools.web_search.serp.google_trends import google_trends_search
from tools.web_search.serp.home_depot_search import home_depot_search
from tools.web_search.serp.yahoo_search import yahoo_search
from tools.web_search.serp.yelp_search import yelp_search
from tools.web_search.serp.youtube_search import youtube_search
from tools.web_search.serp.google_immersive_product import (
    google_immersive_product_search,
)
from dynamic_tool_wrapper.dynamic_tool_wrapper import DynamicToolWrapper

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in [
        bing_search,
        google_maps_search,
        google_reverse_image_search,
        google_lens_search,
        google_hotels_search,
        google_patents_search,
        google_local_services_search,
        google_search,
        google_scholar_search,
        google_news_search,
        google_shopping_search,
        ebay_search,
        google_events_search,
        google_finance_search,
        google_flights_search,
        google_food_search,
        google_jobs_search,
        google_playstore_search,
        google_product_search,
        google_trends_search,
        home_depot_search,
        yahoo_search,
        yelp_search,
        youtube_search,
        google_immersive_product_search,
    ]
]
