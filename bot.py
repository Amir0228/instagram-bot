import os
import re
import shutil
import instaloader
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

TOKEN = "8575484611:AAGfAqYlYqsg3lIYeVxcCNqjqxcHlccwVWY"

L = instaloader.Instaloader(
    download_videos=True,
    download_video_thumbnails=False,
    download_comments=False,
    save_metadata=False
)

async def download_instagram(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "instagram.com" not in url:
        await update.message.reply_text("لینک معتبر بفرست ❌")
        return

    await update.message.reply_text("در حال دانلود... ⏳")

    try:
        # پوشه اصلی دانلود
        base_folder = "downloads"
        if not os.path.exists(base_folder):
            os.mkdir(base_folder)

        shortcode = re.findall(r"/(p|reel|tv)/([^/?]+)", url)[0][1]
        post_folder = os.path.join(base_folder, shortcode)

        # اگه فولدر قبلی برای همین پست بود پاکش کن
        if os.path.exists(post_folder):
            shutil.rmtree(post_folder)

        # دانلود پست
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        L.download_post(post, target=base_folder)

        # ارسال فایل‌ها فقط از فولدر همین پست
        for file in os.listdir(post_folder):
            filepath = os.path.join(post_folder, file)
            if file.endswith(".mp4"):
                await update.message.reply_video(open(filepath, "rb"))
            elif file.endswith(".jpg"):
                await update.message.reply_photo(open(filepath, "rb"))

        # بعد از ارسال، فولدر همین پست رو پاک کن
        shutil.rmtree(post_folder)

    except Exception as e:
        print("Error:", e)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_instagram))

print("Bot is running...")
app.run_polling()