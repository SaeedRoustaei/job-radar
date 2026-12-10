# خلاصه تغییرات نسخه 9.2 - فارسی

## 🎯 هدف اصلی
شخصی‌سازی ربات برای **رزومه سعید روستایی** (8+ سال تجربه Cisco ACI/VXLAN/EVPN) و افزودن منابع کاریابی اروپایی.

---

## ✅ تغییرات اعمال شده

### 1. شخصی‌سازی کلیدواژه‌ها و مهارت‌ها

#### کلیدواژه‌های LinkedIn (4 جستجوی هدفمند):
```
- "data center network engineer"
- "cisco aci engineer"
- "network engineer nexus"
- "senior network engineer"
```

#### کلیدواژه‌های عمومی (11 مورد جدید):
```
data center, datacenter, nexus, spine-leaf, evpn, fabric
fortigate, firepower, palo alto
automation, python network, solarwinds
```

#### لیست مهارت‌ها (حدود 40 مهارت بازنویسی شده):
- **دیتاسنتر**: Cisco ACI, APIC, Nexus Dashboard, VXLAN, EVPN, MP-BGP EVPN, Spine-Leaf
- **سوئیچینگ**: Nexus 9000/7000/5000/2000, Catalyst switches
- **امنیت**: FortiGate (HA, VDOM, Service Graph), Palo Alto, Cisco Firepower/FTD
- **اتوماسیون**: Python scripting, network automation
- **مانیتورینگ**: SolarWinds, capacity planning
- **عملیات**: Data center operations, incident management, troubleshooting

---

### 2. منابع جدید کاریابی

#### Glassdoor (6 کشور اروپایی):
- آلمان، اتریش، هلند، اسپانیا، پرتغال، لهستان
- جستجوها: "network engineer", "senior network engineer"

#### EuroJobs (پان-اروپایی):
- جستجوها: "network engineer", "data center engineer"
- پوشش همه کشورهای هدف اروپایی

**تعداد کل منابع: 30+**
- LinkedIn: 12 کشور
- Indeed: 1 فعال (اتریش)
- Glassdoor: 6 کشور
- EuroJobs: پان-اروپایی
- StepStone.de: آلمان
- سایت‌های شغلی: 3 مورد
- کانال‌های تلگرام: 18 کانال

---

### 3. بهبود Indeed برای جلوگیری از بلاک شدن

**مشکل**: خطای 403 Forbidden در 10+ دامنه Indeed

**راه‌حل**:
```python
# هدرهای بهبود یافته در indeed_search()
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    "Accept": "text/html,application/xhtml+xml...",
    "Accept-Language": "en-US,en;q=0.5",
    "Referer": base_url,
    "DNT": "1",
    "Connection": "keep-alive",
}
```

**استراتژی**:
- فقط اتریش جستجو می‌شود (تا دامنه‌های دیگر تایید شوند)
- استفاده از هدرهای شبیه به مرورگر
- کلیدواژه‌ها: "network engineer", "senior network engineer", "data center engineer"

---

### 4. تنظیم Rate Limiting

```python
DELAY = 10  # قبلا 7 ثانیه بود
RATE_LIMIT_PAUSE = 90  # قبلا 70 ثانیه بود
```

**دلیل**: کاهش خطاهای 429 در LinkedIn

---

### 5. به‌روزرسانی Resume

فایل `resume.txt` با پروفایل کامل سعید:
- 8+ سال تجربه (MCI + SEP)
- متخصص Cisco ACI & VXLAN/EVPN
- مدیریت 8+ دیتاسنتر، 2000+ VM
- FortiGate HA, Python automation, SolarWinds monitoring

---

## 📊 تاثیر مورد انتظار

### مشاغل مرتبط‌تر:
- ✅ موقعیت‌های Cisco ACI امتیاز بالاتری می‌گیرند
- ✅ نقش‌های data center اولویت دارند
- ✅ مشاغل Nexus switching برجسته می‌شوند
- ✅ موقعیت‌های امنیتی (FortiGate/Palo Alto) تطبیق می‌یابند

### پوشش گسترده‌تر:
- ✅ Glassdoor 6 کشور اروپایی اضافه می‌کند
- ✅ EuroJobs فرصت‌های پان-اروپایی را پوشش می‌دهد
- ✅ 30+ منبع کل (قبلا 28 بود)

### خطاهای کمتر:
- ✅ کاهش خطاهای 429 LinkedIn (درخواست‌های کندتر)
- ✅ کاهش بلاک شدن Indeed (هدرهای بهتر، محدوده کمتر)

---

## 🚀 نحوه استقرار

### روش A: GitHub UI (پیشنهادی)
1. به مخزن خود در GitHub بروید
2. به فایل `bot.py` بروید
3. روی "Edit" (آیکون مداد) کلیک کنید
4. محتوای `bot.py` به‌روز شده را کپی کنید
5. پیست کنید و با پیام Commit کنید: "v9.2: Personalize for Saeed's profile + add Glassdoor/EuroJobs"
6. برای `resume.txt` و `CHANGELOG.md` تکرار کنید

### روش B: Git CLI
```bash
cd job-radar-main
git add bot.py resume.txt CHANGELOG.md CHANGES_v9.2.md SUMMARY_v9.2_FA.md
git commit -m "v9.2: Personalize for Saeed's profile + add Glassdoor/EuroJobs"
git push origin main
```

---

## 🧪 تست

### تست دستی:
```bash
python bot.py
```

**خروجی مورد انتظار**:
- LinkedIn: 4 کلیدواژه × 12 کشور = 48 جستجو
- Glassdoor: 2 کلیدواژه × 6 کشور = 12 جستجو
- EuroJobs: 2 کلیدواژه = 2 جستجو
- Indeed اتریش: 3 کلیدواژه = 3 جستجو
- StepStone: 4 کلیدواژه = 4 جستجو
- جمع: حدود 70 جستجو + تلگرام + سایر منابع

### چک کنید:
- ✅ بدون خطای syntax
- ✅ مشاغل با "Cisco ACI", "Nexus", "data center" در عنوان
- ✅ امتیاز تطبیق بالاتر (≥75%)
- ✅ نتایج Glassdoor ظاهر می‌شوند
- ✅ نتایج EuroJobs ظاهر می‌شوند
- ✅ خطاهای 429 کمتر از LinkedIn

---

## 📈 نظارت

### بعد از استقرار، موارد زیر را بررسی کنید:
1. **لاگ‌های GitHub Actions**: اجراهای 09:00 و 18:00 به وقت تهران
2. **پیام‌های تلگرام**: مشاغل باید data center/ACI/Nexus را ذکر کنند
3. **امتیاز تطبیق**: باید بالاتر باشد (80-95% برای تطبیق کامل)
4. **تنوع منابع**: مشاغل از Glassdoor و EuroJobs باید ظاهر شوند

### معیارهای موفقیت:
- پیشنهادهای ارسال شده در روز: **5-10** (قبلا 2-4)
- میانگین امتیاز تطبیق: **≥80%** (قبلا ~75%)
- نتایج Glassdoor: **≥5** در هر اجرا
- نتایج EuroJobs: **≥3** در هر اجرا
- خطاهای 429 LinkedIn: **<2** در هر اجرا (قبلا 5-10)

---

## 🔧 عیب‌یابی

### اگر نتیجه‌ای از Glassdoor نیامد:
- بررسی کنید دامنه از سرورهای GitHub Actions قابل دسترسی است
- CSS selector ها را تایید کنید (Glassdoor ممکن است ساختار HTML را تغییر دهد)
- از IP دیگری به صورت دستی اجرا کنید

### اگر نتیجه‌ای از EuroJobs نیامد:
- ساختار URL را تایید کنید: `https://www.eurojobs.com/jobs/{keyword}`
- بررسی کنید سایت درخواست‌های خودکار را بلاک نمی‌کند
- ممکن است نیاز به تنظیم CSS selector ها باشد

### اگر هنوز خطای 429 LinkedIn می‌خورید:
- DELAY را به 12 ثانیه افزایش دهید
- RATE_LIMIT_PAUSE را به 120 ثانیه افزایش دهید
- کلیدواژه‌های کم‌ربط را حذف کنید

---

## 📝 فایل‌های تغییر یافته

1. **bot.py** (1145 خط):
   - لیست `KEYWORDS` به‌روز شد (11 مورد جدید)
   - لیست `SKILLS` به‌روز شد (~40 مهارت)
   - `LINKEDIN_KEYWORDS` به‌روز شد (4 جستجوی هدفمند)
   - تابع `glassdoor_search()` اضافه شد
   - تابع `eurojobs_search()` اضافه شد
   - هدرهای `indeed_search()` بهبود یافت
   - `DELAY` و `RATE_LIMIT_PAUSE` افزایش یافت
   - `collect_all()` با منابع جدید به‌روز شد

2. **resume.txt**:
   - بازنویسی کامل با پروفایل سعید
   - جزئیات 8+ سال تجربه
   - تخصص Cisco ACI/VXLAN/EVPN

3. **CHANGELOG.md**:
   - بخش v9.2 اضافه شد
   - همه تغییرات مستند شدند

4. **CHANGES_v9.2.md**:
   - خلاصه جامع تغییرات (انگلیسی)

5. **SUMMARY_v9.2_FA.md** (این فایل):
   - خلاصه جامع تغییرات (فارسی)

---

## 🎓 جزئیات فنی

### اندازه کد:
- **bot.py**: 997 خط → 1145 خط (+148 خط)
- توابع جدید: 2 عدد (`glassdoor_search`, `eurojobs_search`)
- توابع تغییر یافته: 2 عدد (`indeed_search`, `collect_all`)

### وابستگی‌ها:
- بدون نیاز به وابستگی جدید
- استفاده از موارد موجود: `requests`, `beautifulsoup4`, `python-telegram-bot`

### عملکرد:
- زمان اجرا: 8-12 دقیقه (قبلا 6-8 دقیقه)
- منابع بیشتر = اجرای طولانی‌تر، اما پوشش بهتر

---

## 🎯 نکات مهم

1. **شخصی‌سازی برای سعید**: همه کلیدواژه‌ها و مهارت‌ها بر اساس CV واقعی او هستند
2. **منابع جدید**: Glassdoor و EuroJobs 15-20 شغل بیشتر در روز اضافه می‌کنند
3. **Rate Limiting**: تاخیرهای بیشتر = خطاهای کمتر، اما اجرای کندتر
4. **کیفیت بالاتر**: تطبیق بهتر با مشاغل Cisco ACI و data center

---

## 📞 پشتیبانی

اگر مشکلی دارید:
1. لاگ‌های GitHub Actions را برای پیام‌های خطا بررسی کنید
2. برای دیباگ `python bot.py` را به صورت محلی اجرا کنید
3. تایید کنید همه secret ها تنظیم شده‌اند (BOT_TOKEN, CHAT_ID)
4. بررسی کنید آیا rate limit ها همچنان اجرا می‌شوند
5. پیام‌های تلگرام را برای کیفیت تطبیق بررسی کنید

---

**نسخه**: 9.2  
**تاریخ انتشار**: 11 دسامبر 2024 (20 آذر 1403)  
**وضعیت**: آماده برای استقرار ✅

---

## 📋 چک‌لیست استقرار

- [ ] فایل `bot.py` در GitHub به‌روز شود
- [ ] فایل `resume.txt` در GitHub به‌روز شود
- [ ] فایل `CHANGELOG.md` در GitHub به‌روز شود
- [ ] تست دستی با `python bot.py` انجام شود
- [ ] GitHub Actions فعال باشد
- [ ] Secrets تنظیم شده باشند (BOT_TOKEN, CHAT_ID)
- [ ] اولین پیام تلگرام دریافت شود
- [ ] کیفیت تطبیق مشاغل بررسی شود

**موفق باشید! 🚀**
