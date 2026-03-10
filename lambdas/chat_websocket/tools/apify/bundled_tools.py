from tools.apify.airbnb_scraper import fetch_airbnb_listings
from tools.apify.amazon_product_scraper import (
    fetch_amazon_product,
    # search_amazon_store,
    fetch_amazon_reviews
) 
from tools.apify.contact_details_scraper import fetch_contact_details
from tools.apify.ebay_scraper import fetch_ebay_product
from tools.apify.facebook_scraper import (
    fetch_facebook_page,
    fetch_facebook_post,
    fetch_facebook_marketplace,
    fetch_facebook_reviews,
    fetch_facebook_photos,
    fetch_facebook_comments,
    fetch_facebook_groups,
    fetch_facebook_events,
    fetch_facebook_hashtag,
)
from tools.apify.instagram_scraper import fetch_instagram_posts, fetch_instagram_reels
from tools.apify.linkedin_scraper import (
    fetch_linkedin_profile,
    fetch_linkedin_post,
    fetch_linkedin_jobs,
    fetch_linkedin_sales_navigator,
)
from tools.apify.reddit_scraper import fetch_reddit_post
from tools.apify.snapchat_scraper import fetch_snapchat_profile
from tools.apify.threads_scraper import fetch_threads, fetch_threads_profile
from tools.apify.tiktok_video_scraper_and_downloader import fetch_tiktok_videos
from tools.apify.tiktok_scraper import fetch_tiktok_hashtag, fetch_tiktok_post
from tools.apify.tripadvisor_scraper import fetch_tripadvisor_listings
from tools.apify.twitter_scraper import fetch_twitter
from tools.apify.zillow_scraper import fetch_zillow_listings
from tools.apify.quora_scraper import fetch_quora_data
from tools.apify.dribbble_scraper import fetch_dribbble_designers
from tools.apify.upwork_scraper import fetch_upwork_jobs
from tools.apify.youtube_scraper import (
    fetch_youtube_videos,
    fetch_youtube_channel_videos,
    fetch_youtube_shorts,
    fetch_youtube_video_comments
)
from tools.apify.bluesky_scraper import (
    fetch_bluesky_posts,
    fetch_bluesky_users
)
from tools.apify.shopify_scraper import fetch_shopify_products
from tools.apify.github_scraper import (
    fetch_github_users,
    fetch_github_search_results,
    fetch_github_trending
)
from tools.apify.contact_leads_scraper import fetch_social_media_leads
from tools.apify.crunchbase_scraper import fetch_crunchbase_data
from tools.apify.indeed_scraper import fetch_indeed_jobs
from tools.apify.ebook_scraper import fetch_ebook_data
from tools.apify.booking_scraper import (
    fetch_booking_data,
    fetch_booking_reviews
)
from tools.apify.greenhouse_job_scraper import fetch_greenhouse_jobs
from tools.apify.proxy_scraper import fetch_proxies
from tools.apify.news_scraper import fetch_news_articles
from tools.apify.apollo_scraper import fetch_apollo_data
from tools.apify.aliexpress_scaper import fetch_aliexpress_data

from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)

TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in  [
        fetch_airbnb_listings,
        fetch_amazon_product,
        # search_amazon_store,
        fetch_amazon_reviews,
        fetch_contact_details,
        fetch_ebay_product,
        fetch_facebook_page,
        fetch_facebook_post,
        fetch_facebook_marketplace,
        fetch_facebook_reviews,
        fetch_facebook_photos,
        fetch_facebook_comments,
        fetch_facebook_groups,
        fetch_facebook_events,
        fetch_facebook_hashtag,
        fetch_instagram_posts,
        fetch_instagram_reels,
        fetch_linkedin_profile,
        fetch_linkedin_post,
        fetch_linkedin_jobs,
        fetch_linkedin_sales_navigator,
        fetch_reddit_post,
        fetch_snapchat_profile,
        fetch_threads,
        fetch_threads_profile,
        fetch_tiktok_videos,
        fetch_tiktok_hashtag,
        fetch_tiktok_post,
        fetch_tripadvisor_listings,
        fetch_twitter,
        fetch_zillow_listings,
        fetch_shopify_products,
        fetch_quora_data,
        fetch_dribbble_designers,
        fetch_upwork_jobs,
        fetch_youtube_videos,
        fetch_youtube_channel_videos,
        fetch_youtube_shorts,
        fetch_youtube_video_comments,
        fetch_bluesky_posts,
        fetch_bluesky_users,
        fetch_github_users,
        fetch_github_search_results,
        fetch_github_trending,
        fetch_social_media_leads,
        fetch_crunchbase_data,
        fetch_indeed_jobs,
        fetch_ebook_data,
        fetch_booking_data,
        fetch_booking_reviews,
        fetch_greenhouse_jobs,
        fetch_proxies,
        fetch_news_articles,
        fetch_apollo_data,
        fetch_aliexpress_data,
    ]
]
