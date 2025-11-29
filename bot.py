"""
Manus Telegram Bot
بوت Telegram متكامل يتصل بـ Manus API
يدعم الرسائل النصية، إرسال واستقبال الملفات، والمحادثات المتعددة
"""

import os
import logging
from typing import Dict
from dotenv import load_dotenv
from telegram import Update, Document, PhotoSize
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from manus_client import ManusClient

# تحميل المتغيرات من ملف .env
load_dotenv()

# إعداد السجلات
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# تهيئة عميل Manus
MANUS_API_KEY = os.getenv('MANUS_API_KEY')
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

if not MANUS_API_KEY:
    raise ValueError("❌ MANUS_API_KEY غير موجود في ملف .env")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("❌ TELEGRAM_BOT_TOKEN غير موجود في ملف .env")

manus = ManusClient(MANUS_API_KEY)

# تخزين معرفات المهام لكل مستخدم (للمحادثات المتعددة)
user_tasks: Dict[int, str] = {}


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /start"""
    welcome_message = """
🤖 **مرحباً بك في Manus Bot!**

أنا بوت ذكي متصل بـ Manus AI. يمكنني مساعدتك في:

✅ الإجابة على أسئلتك
✅ إنشاء وتحرير الملفات
✅ تحليل الملفات والصور
✅ تصحيح الأكواد والنصوص
✅ البحث والتحليل المتعمق

**كيفية الاستخدام:**
- أرسل لي أي سؤال أو طلب
- أرسل ملف مع وصف لما تريد فعله به
- أرسل صورة مع سؤال عنها

**الأوامر المتاحة:**
/start - عرض هذه الرسالة
/new - بدء محادثة جديدة
/help - المساعدة

ابدأ الآن بإرسال رسالتك! 💬
"""
    await update.message.reply_text(welcome_message, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /help"""
    help_message = """
📖 **دليل الاستخدام**

**الأوامر:**
• `/start` - رسالة الترحيب
• `/new` - بدء محادثة جديدة (مسح السياق السابق)
• `/help` - عرض هذا الدليل

**إرسال الرسائل:**
فقط اكتب رسالتك وأرسلها، وسأرد عليك باستخدام Manus AI.

**إرسال الملفات:**
1. أرسل الملف (مستند، صورة، PDF، إلخ)
2. أضف تعليق يوضح ما تريد فعله بالملف
مثال: "راجع هذا الكود وصحح الأخطاء"

**أمثلة على الطلبات:**
• "اكتب لي دالة Python لحساب فيبوناتشي"
• "لخص هذا المقال في 3 نقاط"
• "صحح الأخطاء في هذا الكود" (مع إرفاق ملف)
• "ما المشكلة في هذه الصورة؟" (مع إرفاق صورة)

**ملاحظات:**
- المحادثات مستمرة (يتذكر السياق)
- استخدم `/new` لبدء موضوع جديد
- يمكنك إرسال ملفات متعددة

تواصل معي الآن! 🚀
"""
    await update.message.reply_text(help_message, parse_mode='Markdown')


async def new_conversation_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج أمر /new - بدء محادثة جديدة"""
    user_id = update.effective_user.id
    
    # حذف معرف المهمة السابق
    if user_id in user_tasks:
        del user_tasks[user_id]
    
    await update.message.reply_text(
        "✅ تم بدء محادثة جديدة!\n\n"
        "يمكنك الآن إرسال رسالتك أو ملفك."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج الرسائل النصية"""
    user_id = update.effective_user.id
    user_message = update.message.text
    
    # إرسال رسالة "جاري الكتابة..."
    await update.message.chat.send_action(action="typing")
    
    logger.info(f"رسالة من المستخدم {user_id}: {user_message}")
    
    # التحقق من وجود محادثة سابقة
    task_id = user_tasks.get(user_id)
    
    try:
        if task_id:
            # متابعة المحادثة الموجودة
            result = manus.continue_conversation(task_id, user_message)
        else:
            # إنشاء مهمة جديدة
            result = manus.create_task(user_message)
        
        # التحقق من وجود خطأ
        if "error" in result:
            await update.message.reply_text(
                f"❌ حدث خطأ: {result['error']}\n\n"
                "حاول مرة أخرى أو استخدم /new لبدء محادثة جديدة."
            )
            return
        
        # حفظ معرف المهمة للمحادثات المستقبلية
        if "task_id" in result:
            user_tasks[user_id] = result["task_id"]
        
        # إعداد الرد
        response_text = "✅ **تم إنشاء المهمة بنجاح!**\n\n"
        
        if "task_title" in result:
            response_text += f"📋 **العنوان:** {result['task_title']}\n\n"
        
        if "task_url" in result:
            response_text += f"🔗 **رابط المهمة:** {result['task_url']}\n\n"
            response_text += "يمكنك متابعة تنفيذ المهمة من خلال الرابط أعلاه.\n\n"
        
        if "share_url" in result:
            response_text += f"🌐 **رابط المشاركة:** {result['share_url']}\n\n"
        
        response_text += "💡 **ملاحظة:** يمكنك متابعة المحادثة بإرسال رسائل إضافية، أو استخدام `/new` لبدء محادثة جديدة."
        
        await update.message.reply_text(response_text, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"خطأ في معالجة الرسالة: {str(e)}")
        await update.message.reply_text(
            f"❌ حدث خطأ غير متوقع: {str(e)}\n\n"
            "يرجى المحاولة مرة أخرى."
        )


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج الملفات المرسلة"""
    user_id = update.effective_user.id
    document: Document = update.message.document
    caption = update.message.caption or "قم بتحليل هذا الملف"
    
    await update.message.reply_text("📥 جاري تحميل الملف...")
    
    try:
        # تحميل الملف
        file = await context.bot.get_file(document.file_id)
        file_path = f"/tmp/{document.file_name}"
        await file.download_to_drive(file_path)
        
        logger.info(f"تم تحميل الملف: {document.file_name}")
        
        await update.message.reply_text("⏳ جاري رفع الملف إلى Manus...")
        
        # رفع الملف إلى Manus وإنشاء مهمة
        result = manus.create_task_with_file(caption, file_path)
        
        # حذف الملف المؤقت
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # التحقق من وجود خطأ
        if "error" in result:
            await update.message.reply_text(
                f"❌ حدث خطأ: {result['error']}\n\n"
                "حاول مرة أخرى."
            )
            return
        
        # حفظ معرف المهمة
        if "task_id" in result:
            user_tasks[user_id] = result["task_id"]
        
        # إعداد الرد
        response_text = "✅ **تم رفع الملف وإنشاء المهمة!**\n\n"
        response_text += f"📄 **الملف:** {document.file_name}\n"
        response_text += f"📝 **الطلب:** {caption}\n\n"
        
        if "task_url" in result:
            response_text += f"🔗 **رابط المهمة:** {result['task_url']}\n\n"
        
        response_text += "يمكنك متابعة تنفيذ المهمة من خلال الرابط أعلاه."
        
        await update.message.reply_text(response_text, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"خطأ في معالجة الملف: {str(e)}")
        await update.message.reply_text(
            f"❌ حدث خطأ في معالجة الملف: {str(e)}\n\n"
            "يرجى المحاولة مرة أخرى."
        )


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج الصور المرسلة"""
    user_id = update.effective_user.id
    photo: PhotoSize = update.message.photo[-1]  # أعلى جودة
    caption = update.message.caption or "قم بتحليل هذه الصورة"
    
    await update.message.reply_text("📷 جاري تحميل الصورة...")
    
    try:
        # تحميل الصورة
        file = await context.bot.get_file(photo.file_id)
        file_path = f"/tmp/photo_{photo.file_id}.jpg"
        await file.download_to_drive(file_path)
        
        logger.info(f"تم تحميل الصورة: {photo.file_id}")
        
        await update.message.reply_text("⏳ جاري رفع الصورة إلى Manus...")
        
        # رفع الصورة إلى Manus وإنشاء مهمة
        result = manus.create_task_with_file(caption, file_path)
        
        # حذف الملف المؤقت
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # التحقق من وجود خطأ
        if "error" in result:
            await update.message.reply_text(
                f"❌ حدث خطأ: {result['error']}\n\n"
                "حاول مرة أخرى."
            )
            return
        
        # حفظ معرف المهمة
        if "task_id" in result:
            user_tasks[user_id] = result["task_id"]
        
        # إعداد الرد
        response_text = "✅ **تم رفع الصورة وإنشاء المهمة!**\n\n"
        response_text += f"📝 **الطلب:** {caption}\n\n"
        
        if "task_url" in result:
            response_text += f"🔗 **رابط المهمة:** {result['task_url']}\n\n"
        
        response_text += "يمكنك متابعة تنفيذ المهمة من خلال الرابط أعلاه."
        
        await update.message.reply_text(response_text, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"خطأ في معالجة الصورة: {str(e)}")
        await update.message.reply_text(
            f"❌ حدث خطأ في معالجة الصورة: {str(e)}\n\n"
            "يرجى المحاولة مرة أخرى."
        )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالج الأخطاء العامة"""
    logger.error(f"حدث خطأ: {context.error}")
    
    if update and update.message:
        await update.message.reply_text(
            "❌ حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى.\n\n"
            "إذا استمرت المشكلة، استخدم /new لبدء محادثة جديدة."
        )


def main() -> None:
    """الدالة الرئيسية لتشغيل البوت"""
    # إنشاء التطبيق مع معالجة أفضل للأخطاء
    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .concurrent_updates(True)
        .build()
    )
    
    # إضافة معالجات الأوامر
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("new", new_conversation_command))
    
    # إضافة معالجات الرسائل
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    # إضافة معالج الأخطاء
    application.add_error_handler(error_handler)
    
    # بدء البوت
    logger.info("🚀 البوت يعمل الآن...")
    print("🤖 Manus Telegram Bot بدأ العمل!")
    print("اضغط Ctrl+C للإيقاف")
    
    # تشغيل البوت مع معالجة أفضل للـ conflicts
    application.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,  # تجاهل التحديثات المعلقة
        close_loop=False
    )


if __name__ == '__main__':
    main()
