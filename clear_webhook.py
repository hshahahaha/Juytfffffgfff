"""
سكريبت لحذف Webhook وحل مشكلة Conflict
يجب تشغيله قبل بدء البوت إذا كانت هناك مشاكل
"""

import os
import requests
from dotenv import load_dotenv

# تحميل المتغيرات
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

if not TELEGRAM_BOT_TOKEN:
    print("❌ خطأ: TELEGRAM_BOT_TOKEN غير موجود")
    exit(1)

# حذف webhook
url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/deleteWebhook"
params = {"drop_pending_updates": True}

try:
    response = requests.post(url, params=params)
    result = response.json()
    
    if result.get("ok"):
        print("✅ تم حذف Webhook بنجاح")
        print("✅ تم حذف التحديثات المعلقة")
        print("\nيمكنك الآن تشغيل البوت بأمان:")
        print("python bot.py")
    else:
        print(f"❌ خطأ: {result.get('description')}")
        
except Exception as e:
    print(f"❌ خطأ في الاتصال: {str(e)}")
