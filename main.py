import os
import sys
import logging
import subprocess
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# تحديث تلقائي لمحرك التحميل علمود ما يوقف عندك أبداً
try:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp"])
except Exception as e:
    print(f"تنبيه التحديث: {e}")

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# حط توكن بوتك هنا يا غالي
TOKEN = "8901734626:AAGOQjpOv4-_NsldbVLirkBQgsW2MdQfaGk"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """رسالة الترحيب أول ما يشغلون البوت"""
    await update.message.reply_text(
        "⚡ هلا بيك في بوت التحميل التلقائي السريع DownX\n\n"
        "📥 بس دزلي رابط الفيديو (تيك توك، إنستا، يوتيوب)، وعوف الباقي علية، راح يجيك الفيديو ركض بدون دوخة وأزرار!"
    )

async def download_and_send_automatically(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """هنا السحر! يستلم الرابط ويحمل فوراً بدون أزرار"""
    url = update.message.text
    if not url.startswith("http"):
        await update.message.reply_text("❌ عيني الرابط مو صحيح، تأكد منه ودزه مرة ثانية.")
        return

    # رسالة مؤقتة للمستخدم علمود يعرف البوت جاي يشتغل
    status_msg = await update.message.reply_text("⏳ جاري سحب الفيديو... ثواني ويصلك 🚀")

    # إعدادات السحب السريع (يختار صيغة MP4 جاهزة ومدموجة علمود ما يضيع وقت بالرندرة)
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': 'downloads/%(id)s.%(ext)s',
        'max_filesize': 100 * 1024 * 1024, # حد أقصى 100 ميجا للمقطع
        'quiet': True,
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            # نتأكد من امتداد الملف
            if not os.path.exists(filename):
                filename = os.path.splitext(filename)[0] + ".mp4"

        await status_msg.edit_text("📤 جاري الرفع إلى تيليجرام... سهمك عالي! 🏎️")

        # إرسال الفيديو مباشرة للمستخدم وية حقوق DownX
        with open(filename, 'rb') as file:
            await update.message.reply_video(
                video=file, 
                caption="⚡ تم التحميل بواسطة نظام DownX المطور \n✨ مشاهدة ممتعة يا طيب!", 
                supports_streaming=True # يخلي الفيديو يشتغل فوراً بدون ما ينتظر التحميل يكمل بتيليجرام
            )

        # مسح الفيديو من الجهاز/السيرفر فوراً علمود ما يترس الذاكرة
        if os.path.exists(filename):
            os.remove(filename)
        await status_msg.delete()

    except Exception as e:
        logger.error(e)
        await status_msg.edit_text("❌ صار خلل بالتحميل! تأكد إنو الفيديو مو بحساب خاص (Private) أو محذوف.")
        if 'filename' in locals() and os.path.exists(filename):
            os.remove(filename)

def main() -> None:
    if not os.path.exists('downloads'):
        os.makedirs('downloads')
        
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    
    # أي نص يجيه يعتبره رابط ويبلش تحميل فوراً
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_and_send_automatically))
    
    print("🚀 بوت DownX السريع اشتغل وهسا جاهز بالخدمة...")
    app.run_polling()

if __name__ == '__main__':
    main()
