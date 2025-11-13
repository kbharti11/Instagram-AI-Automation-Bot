from instagrapi import Client
import os
import re
from datetime import datetime
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image
import torch
import time

# ==== Instagram Auth Setup ====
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
        print("✅ Manual login successful and session saved!")
    except Exception as e:
        print(f"❌ Login failed: {e}")
        raise
    return cl

def extract_hashtags(caption):
    return re.findall(r"#\w+", caption or "")

def print_top_image_posts_by_likes(cl, hashtag="explore", top_n=10, amount=20):
    print(f"\n🔍 Fetching top {amount} posts from #{hashtag}...")
    posts = cl.hashtag_medias_top(hashtag, amount=amount)

    image_posts = [p for p in posts if p.media_type == 1]
    sorted_images = sorted(image_posts, key=lambda p: p.like_count, reverse=True)

    print(f"\n🖼️ Top {top_n} Image Posts by Likes:")
    for i, post in enumerate(sorted_images[:top_n], 1):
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

# ==== Image-to-Hashtag AI Model ====
print("\n🧠 Loading BLIP AI Model (only once)...")
start_model_load = time.time()
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
print(f"✅ Model loaded in {time.time() - start_model_load:.2f} seconds")

keyword_to_hashtags = {
    "beach": ["#beachlife", "#beachvibes", "#oceanview"],
    "sunset": ["#sunset", "#sunsetlover", "#goldenhour"],
    "cat": ["#catsofinstagram", "#meow", "#catlife"],
    "food": ["#foodie", "#instafood", "#yummy"],
    "mountain": ["#mountains", "#hiking", "#natureviews"],
    "sky": ["#skylover", "#skyporn", "#cloudscape"],
    "dog": ["#dogsofinstagram", "#puppylove", "#doglife"],
    "city": ["#cityscape", "#urbanlife", "#cityvibes"],
    "car": ["#carsofinstagram", "#drivestyle", "#luxurycars"],
}

def caption_image(image_path):
    image = Image.open(image_path).convert("RGB")
    inputs = processor(image, return_tensors="pt")
    out = model.generate(**inputs)
    caption = processor.decode(out[0], skip_special_tokens=True)
    return caption

def generate_hashtags(caption):
    hashtags = []
    for keyword, tags in keyword_to_hashtags.items():
        if keyword.lower() in caption.lower():
            hashtags.extend(tags)
    return hashtags if hashtags else ["#instagood", "#trending", "#photooftheday"]

def process_uploaded_image(image_path):
    print(f"\n📸 Processing Image: {image_path}")
    start = time.time()
    caption = caption_image(image_path)
    hashtags = generate_hashtags(caption)
    print(f"📝 Caption            : {caption}")
    print(f"📈 Suggested Hashtags : {' '.join(hashtags)}")
    print(f"⏱️ Captioning Time    : {time.time() - start:.2f} seconds")
    return caption, hashtags

# ==== Main Run Block ====
if __name__ == "__main__":
    total_start = time.time()

    # Instagram Login
    login_start = time.time()
    cl = get_instagram_client()
    print(f"⏱️ Instagram login took {time.time() - login_start:.2f} seconds")

    # Fetch and print top posts
    fetch_start = time.time()
    print_top_image_posts_by_likes(cl, hashtag="explore", top_n=10, amount=20)
    print(f"⏱️ Post fetch took {time.time() - fetch_start:.2f} seconds")

    # Process uploaded image
    uploaded_image_path = "C:/Users/kalpa/Desktop/p2/beautiful-sunset-on-the-beach.jpeg"
    if os.path.exists(uploaded_image_path):
        process_uploaded_image(uploaded_image_path)
    else:
        print(f"\n⚠️ Image file not found: {uploaded_image_path}")

    print(f"\n✅ Total script time: {time.time() - total_start:.2f} seconds")
