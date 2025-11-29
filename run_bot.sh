#!/bin/bash

# سكريبت تشغيل Manus Telegram Bot

echo "🚀 بدء تشغيل Manus Telegram Bot..."

# الانتقال إلى مجلد المشروع
cd "$(dirname "$0")"

# تفعيل البيئة الافتراضية
source venv/bin/activate

# تشغيل البوت
python bot.py
