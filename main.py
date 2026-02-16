import os
import logging
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Logging setup
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# টোকেনটি এনভায়রনমেন্ট ভেরিয়েবল থেকে নেওয়া হবে (নিরাপত্তার জন্য)
TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 হাই! আমাকে যেকোনো TeraBox লিঙ্ক পাঠান, আমি সেটি সরাসরি ভিডিও হিসেবে দেওয়ার চেষ্টা করব।")

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    if "terabox" in url or "nephobox" in url or "teraboxapp" in url:
        msg = await update.message.reply_text("⏳ ভিডিওটি প্রসেস করা হচ্ছে... সাইজ বড় হলে সময় লাগতে পারে।")
        
        # yt-dlp অপশন
        ydl_opts = {
            'format': 'best',
            'quiet': True,
            'no_warnings': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                video_url = info.get('url')
                title = info.get('title', 'video')

                # সরাসরি ভিডিও হিসেবে পাঠানো (৫0MB এর নিচে হলে ভালো কাজ করে)
                await update.message.reply_video(video=video_url, caption=f"🎬 {title}\n\nধন্যবাদ আমাদের সাথে থাকার জন্য।")
                await msg.delete()
        except Exception as e:
            logging.error(e)
            await msg.edit_text("❌ দুঃখিত! ভিডিওটি সরাসরি পাঠানো সম্ভব হলো না। লিঙ্কটি কাজ করছে না বা ফাইলটি অনেক বড়।")
    else:
        await update.message.reply_text("⚠️ এটি সঠিক TeraBox লিঙ্ক নয়।")

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_link))
    app.run_polling()
