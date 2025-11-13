from instagrapi import Client
import re
import os
from datetime import datetime

USERNAME = "minime_1109"
PASSWORD = "Kalpana@1109"
SESSION_FILE = "session.json"

def get_instagram_client():
    cl = Client()
    if os.path.exists(SESSION_FILE):
        try:
            print("🔁 Loading saved session...")
            cl.load_settings(SESSION_FILE)
            cl.login(USERNAME, PASSWORD)
            print("✅ Logged in using saved session!")
        except Exception as e:
            print(f"⚠️ Failed to load session: {e}")
            cl = manual_login(cl)
    else:
        print("📦 No session file found. Logging in manually...")
        cl = manual_login(cl)
    return cl

def manual_login(cl):
    try:
        cl.login(USERNAME, PASSWORD)
        cl.dump_settings(SESSION_FILE)
        print("✅ Manual login successful and session saved!")
    except Exception as e:
        print(f"❌ Login failed: {e}")
        raise
    return cl

def extract_hashtags(caption):
    return re.findall(r"#\w+", caption or "")

def get_view_count(cl, pk):
    try:
        media = cl.media_info(pk)
        return (
            getattr(media, 'video_view_count', None) or
            getattr(media, 'play_count', None) or
            getattr(media, 'view_count', None) or
            0
        )
    except Exception as e:
        print(f"⚠️ Error getting view count for pk={pk}: {e}")
        return 0

def print_top_posts_by_type(cl, hashtag="explore", top_n=10):
    print(f"\n🔍 Trying to fetch top posts from #{hashtag}...")

    try:
        posts = cl.hashtag_medias_top(hashtag, amount=20)  # Use amount=100 for full
        print(f"✅ Successfully fetched {len(posts)} posts from #{hashtag}")
    except Exception as e:
        print(f"❌ Failed to fetch posts from #{hashtag}: {e}")
        fallback_tag = "nature"
        print(f"🔁 Falling back to #{fallback_tag}...")
        try:
            posts = cl.hashtag_medias_top(fallback_tag, amount=20)
            print(f"✅ Fetched {len(posts)} posts from fallback #{fallback_tag}")
            hashtag = fallback_tag
        except Exception as e:
            print(f"❌ Failed again: {e}")
            return

    image_posts = [p for p in posts if p.media_type == 1 and p.like_count > 1000]
    reel_posts = [p for p in posts if p.media_type == 2]

    reel_view_data = []
    print(f"\n🔎 Checking view counts for {len(reel_posts)} reels...")
    for idx, post in enumerate(reel_posts):
        print(f"  • Getting views for reel {idx+1}/{len(reel_posts)}...", end="\r")
        views = get_view_count(cl, post.pk)
        if views > 10000:
            reel_view_data.append((post, views))
    print("✅ View check done.")

    # Sort both
    image_posts = sorted(image_posts, key=lambda p: p.like_count, reverse=True)
    reel_view_data = sorted(reel_view_data, key=lambda x: x[1], reverse=True)

    print(f"\n🖼️ Top {top_n} Image Posts (likes > 1000):")
    for i, post in enumerate(image_posts[:top_n], 1):
        print(f"\n====== IMAGE POST #{i} ======")
        print(f"USERNAME   : {post.user.username}")
        print(f"LIKES      : {post.like_count}")
        print(f"COMMENTS   : {post.comment_count}")
        print(f"POSTED AT  : {post.taken_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"CAPTION    : {post.caption_text or '[No caption]'}")
        print(f"HASHTAGS   : {extract_hashtags(post.caption_text)}")
        print(f"IMAGE URL  : {post.thumbnail_url}")
        print(f"POST LINK  : https://www.instagram.com/p/{post.code}/")
        print("=" * 40)

    print(f"\n🎥 Top {top_n} Reels/Videos (views > 10,000):")
    for i, (post, views) in enumerate(reel_view_data[:top_n], 1):
        print(f"\n====== REEL POST #{i} ======")
        print(f"USERNAME   : {post.user.username}")
        print(f"LIKES      : {post.like_count}")
        print(f"COMMENTS   : {post.comment_count}")
        print(f"POSTED AT  : {post.taken_at.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"CAPTION    : {post.caption_text or '[No caption]'}")
        print(f"HASHTAGS   : {extract_hashtags(post.caption_text)}")
        print(f"REEL LINK  : https://www.instagram.com/reel/{post.code}/")
        print(f"VIEWS      : {views}")
        print("=" * 40)

if __name__ == "__main__":
    cl = get_instagram_client()
    print_top_posts_by_type(cl, hashtag="explore", top_n=10)
