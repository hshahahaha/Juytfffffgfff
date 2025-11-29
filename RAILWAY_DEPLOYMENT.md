# 🚂 دليل نشر Manus Telegram Bot على Railway

هذا الدليل يشرح خطوة بخطوة كيفية نشر البوت على منصة Railway للعمل بشكل دائم في السحابة.

## 📋 المتطلبات

قبل البدء، تأكد من توفر:
- حساب على Railway (مجاني أو مدفوع)
- Telegram Bot Token من @BotFather
- Manus API Key من حسابك على Manus

## 🚀 خطوات النشر

### الطريقة الأولى: النشر من GitHub (موصى بها)

#### 1. رفع الكود إلى GitHub

```bash
# في مجلد المشروع
git init
git add .
git commit -m "Initial commit: Manus Telegram Bot"

# إنشاء repository جديد على GitHub ثم:
git remote add origin https://github.com/YOUR_USERNAME/manus-telegram-bot.git
git branch -M main
git push -u origin main
```

#### 2. ربط المشروع بـ Railway

1. اذهب إلى https://railway.app
2. سجل دخولك أو أنشئ حساب جديد
3. اضغط على **"New Project"**
4. اختر **"Deploy from GitHub repo"**
5. اختر repository الذي أنشأته
6. Railway سيكتشف تلقائياً أنه مشروع Python ويبدأ النشر

#### 3. إضافة المتغيرات البيئية (Environment Variables)

في صفحة المشروع على Railway:

1. اذهب إلى تبويب **"Variables"**
2. أضف المتغيرات التالية:

```
TELEGRAM_BOT_TOKEN=8205086921:AAEC0GRjuDZF7nUYqAIvD7Bxn_FeYh8oSlY
MANUS_API_KEY=sk-D-0vw26SzM5cH7ihLSBHwlvtnkbDjdEDRwelu3EZVp7V1malgz7p3xMjzamGQgJEY5XtUe4CVJmyx9_chCqbNTS5V1_f
MANUS_API_URL=https://api.manus.ai/v1/tasks
ADMIN_USER_ID=1427023555
```

3. اضغط **"Add"** لكل متغير

#### 4. إعادة نشر المشروع

بعد إضافة المتغيرات:
1. اذهب إلى تبويب **"Deployments"**
2. اضغط على **"Redeploy"** أو انتظر النشر التلقائي
3. راقب السجلات (Logs) للتأكد من نجاح التشغيل

### الطريقة الثانية: النشر المباشر من Railway CLI

#### 1. تثبيت Railway CLI

```bash
# على macOS/Linux
curl -fsSL https://railway.app/install.sh | sh

# على Windows (PowerShell)
iwr https://railway.app/install.ps1 | iex
```

#### 2. تسجيل الدخول

```bash
railway login
```

#### 3. ربط المشروع الموجود

```bash
cd /path/to/manus_telegram_bot
railway link
```

اختر المشروع الموجود على Railway (الرابط الذي أعطيته).

#### 4. إضافة المتغيرات البيئية

```bash
railway variables set TELEGRAM_BOT_TOKEN="8205086921:AAEC0GRjuDZF7nUYqAIvD7Bxn_FeYh8oSlY"
railway variables set MANUS_API_KEY="sk-D-0vw26SzM5cH7ihLSBHwlvtnkbDjdEDRwelu3EZVp7V1malgz7p3xMjzamGQgJEY5XtUe4CVJmyx9_chCqbNTS5V1_f"
railway variables set MANUS_API_URL="https://api.manus.ai/v1/tasks"
railway variables set ADMIN_USER_ID="1427023555"
```

#### 5. نشر المشروع

```bash
railway up
```

### الطريقة الثالثة: الرفع اليدوي عبر واجهة Railway

#### 1. ضغط المشروع

```bash
# استثناء البيئة الافتراضية والملفات غير الضرورية
zip -r manus_bot.zip . -x "venv/*" "*.pyc" "__pycache__/*" ".git/*" ".env"
```

#### 2. رفع الملف

1. اذهب إلى مشروعك على Railway
2. اضغط على **"Settings"**
3. ابحث عن خيار **"Deploy from local directory"** أو استخدم GitHub
4. ارفع الملف المضغوط

#### 3. إضافة المتغيرات (كما في الطريقة الأولى)

## 🔍 التحقق من عمل البوت

بعد النشر:

1. **راقب السجلات (Logs)**:
   - في Railway، اذهب إلى تبويب **"Deployments"**
   - اضغط على آخر deployment
   - راقب السجلات للتأكد من رسالة: `🚀 البوت يعمل الآن...`

2. **اختبر البوت على Telegram**:
   - افتح Telegram
   - ابحث عن البوت الخاص بك
   - أرسل `/start`
   - يجب أن يرد البوت فوراً

## 📊 مراقبة الأداء

في لوحة تحكم Railway:

- **Metrics**: راقب استهلاك CPU والذاكرة
- **Logs**: تابع سجلات التشغيل والأخطاء
- **Deployments**: تاريخ جميع عمليات النشر

## ⚙️ الإعدادات المتقدمة

### تفعيل إعادة التشغيل التلقائي

في `railway.json`:
```json
{
  "deploy": {
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

### تحديد موارد الخادم

في إعدادات المشروع على Railway:
- اذهب إلى **"Settings"**
- عدّل **"Resources"** حسب الحاجة

## 🐛 استكشاف الأخطاء

### البوت لا يستجيب

1. **تحقق من السجلات**:
   ```
   Railway → Deployments → View Logs
   ```

2. **تأكد من المتغيرات البيئية**:
   - تحقق من صحة `TELEGRAM_BOT_TOKEN`
   - تحقق من صحة `MANUS_API_KEY`

3. **أعد نشر المشروع**:
   ```bash
   railway up --detach
   ```

### خطأ في الاتصال بـ Manus API

- تحقق من رصيد Credits في حساب Manus
- تأكد من أن API Key لم تنتهي صلاحيته
- راجع سجلات الأخطاء

### البوت يتوقف بعد فترة

- تأكد من أن خطة Railway تدعم التشغيل المستمر
- راجع إعدادات **"Restart Policy"**
- تحقق من عدم وجود أخطاء في الكود

## 💰 التكلفة

Railway يوفر:
- **خطة مجانية**: $5 رصيد شهري (كافي للبوتات الصغيرة)
- **خطة Developer**: $5/شهر + استخدام إضافي
- **خطة Team**: $20/شهر + استخدام إضافي

البوت الخاص بك يستهلك موارد قليلة، لذا الخطة المجانية قد تكون كافية.

## 🔄 التحديثات

لتحديث البوت بعد تعديل الكود:

### إذا كنت تستخدم GitHub:
```bash
git add .
git commit -m "Update bot"
git push
```
Railway سينشر التحديث تلقائياً.

### إذا كنت تستخدم Railway CLI:
```bash
railway up
```

## 📝 ملاحظات مهمة

- **لا تشارك** المتغيرات البيئية مع أي شخص
- **احتفظ بنسخة احتياطية** من المفاتيح في مكان آمن
- **راقب الاستهلاك** لتجنب تجاوز الحد المجاني
- **فعّل التنبيهات** في Railway لتلقي إشعارات عند حدوث مشاكل

## 🎯 الخطوات التالية

بعد نشر البوت بنجاح:
1. اختبر جميع الوظائف (رسائل، ملفات، صور)
2. شارك البوت مع المستخدمين
3. راقب الأداء والأخطاء
4. أضف مميزات جديدة حسب الحاجة

---

**تم بنجاح!** 🎉 البوت الآن يعمل على Railway بشكل دائم.
