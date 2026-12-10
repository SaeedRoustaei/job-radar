# 🚀 نصب و راه‌اندازی Job Radar v9.0

## گام 1️⃣: دانلود پروژه

فایل `job-radar-v9.0.zip` را دانلود کرده و از حالت فشرده خارج کنید.

## گام 2️⃣: آپلود به GitHub

```bash
# پوشه را باز کنید
cd job-radar-main

# Git را مقداردهی اولیه کنید (اگر قبلا نکرده‌اید)
git init

# فایل‌ها را اضافه کنید
git add .

# کامیت اول
git commit -m "Job Radar v9.0 - Initial commit"

# به مخزن GitHub متصل شوید (آدرس مخزن خود را جایگزین کنید)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git

# Push کنید
git branch -M main
git push -u origin main
```

## گام 3️⃣: تنظیم Secrets در GitHub

1. به مخزن خود در GitHub بروید
2. `Settings` → `Secrets and variables` → `Actions`
3. روی `New repository secret` کلیک کنید
4. دو Secret زیر را اضافه کنید:

### Secret اول: BOT_TOKEN
- **Name**: `BOT_TOKEN`
- **Value**: توکن ربات تلگرام (از [@BotFather](https://t.me/BotFather) دریافت کنید)

### Secret دوم: CHAT_ID
- **Name**: `CHAT_ID`
- **Value**: شناسه چت تلگرام شما (از [@userinfobot](https://t.me/userinfobot) دریافت کنید)

## گام 4️⃣: فعال‌سازی GitHub Actions

1. به تب `Actions` در مخزن بروید
2. دکمه `I understand my workflows, enable them` را بزنید
3. تمام! ✅

## گام 5️⃣: ویرایش رزومه (اختیاری)

فایل `resume.txt` را باز کرده و مهارت‌ها و تجربیات خود را به‌روز کنید.

```bash
# ویرایش کنید
nano resume.txt

# کامیت و push کنید
git add resume.txt
git commit -m "Update resume"
git push
```

## 🎯 بررسی عملکرد

بات در زمان‌های زیر به طور خودکار اجرا می‌شود:
- **9:00 صبح** (به وقت تهران)
- **6:00 عصر** (به وقت تهران)

می‌توانید در تب `Actions` لاگ‌ها را ببینید.

## ✅ تست دستی (محلی)

اگر می‌خواهید قبل از push تست کنید:

```bash
# نصب وابستگی‌ها
pip install -r requirements.txt

# تنظیم متغیرهای محیطی
export BOT_TOKEN="your_bot_token"
export CHAT_ID="your_chat_id"

# اجرای تست‌ها
python test_new_features.py

# اجرای بات (یک بار)
python bot.py
```

## 🆘 عیب‌یابی

### بات پیام نمی‌فرستد
- `BOT_TOKEN` و `CHAT_ID` را در GitHub Secrets چک کنید
- لاگ‌های Actions را بررسی کنید

### خطای 429 (Too Many Requests)
- عادی است، بات خودکار 70 ثانیه صبر می‌کند

### هیچ شغلی پیدا نمی‌شود
- `resume.txt` را بررسی کنید
- آستانه تطابق (75%) ممکن است بالا باشد

## 📞 پشتیبانی

اگر مشکلی پیش آمد:
1. لاگ‌های Actions را چک کنید
2. `python test_new_features.py` را اجرا کنید
3. مشکل را با جزئیات گزارش دهید

---

**موفق باشید! 🎉**
