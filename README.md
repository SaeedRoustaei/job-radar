# Job Radar v9.2

Automated job search bot for **Network Engineering** positions across **Middle East, Central Asia, and Europe**.

**🎯 Personalized for Saeed Roustaei**: Cisco ACI, VXLAN/EVPN, Data Center specialist

## 🎯 Features

- 🔍 **Multi-source scraping**: LinkedIn, Indeed, Glassdoor, EuroJobs, StepStone, job boards, Telegram channels
- 🌍 **12 countries**: Iraq, Tajikistan, Armenia, Turkey, Uzbekistan, Azerbaijan, Austria, Germany, Poland, Portugal, Spain, Netherlands
- ✅ **English-only filtering**: Advanced language detection with blacklists
- 🎯 **Smart matching**: Scores jobs against your resume/skills (threshold: 75%+)
- ✈️ **Visa sponsorship detection**: Automatically identifies visa support status
- 📱 **Telegram integration**: Instant notifications with inline buttons
- 📄 **Auto-generated cover letters**: PDF generation on demand
- 🔄 **Continuous operation**: Runs automatically on GitHub Actions

## 🆕 What's New in v9.2

- **Personalized for Saeed's Profile**: Keywords & skills optimized for Cisco ACI, VXLAN/EVPN, Nexus, FortiGate
- **New Sources**: Glassdoor (6 countries) + EuroJobs (pan-European)
- **Better Rate Limiting**: LinkedIn delays increased (10s, 90s pause on 429)
- **Indeed Anti-Block**: Enhanced HTTP headers to avoid 403 errors
- **Updated Resume**: Saeed's 8+ years experience with MCI & SEP

## 🚀 Setup

1. **Fork this repository**

2. **Add GitHub Secrets**:
   - `BOT_TOKEN`: Your Telegram bot token (from [@BotFather](https://t.me/BotFather))
   - `CHAT_ID`: Your Telegram chat ID (use [@userinfobot](https://t.me/userinfobot))

3. **Update `resume.txt`**: Add your skills and experience in English

4. **Enable GitHub Actions**: Go to Actions tab and enable workflows

## 📋 Supported Countries

### Middle East & Central Asia
- 🇮🇶 Iraq (Baghdad, Erbil, Basra, Sulaymaniyah)
- 🇹🇯 Tajikistan (Dushanbe, Khujand)
- 🇦🇲 Armenia (Yerevan, Gyumri)
- 🇹🇷 Turkey (Istanbul, Ankara, Izmir)
- 🇺🇿 Uzbekistan (Tashkent, Samarkand, Bukhara)
- 🇦🇿 Azerbaijan (Baku, Ganja)

### Europe
- 🇦🇹 Austria (Vienna, Salzburg, Graz)
- 🇩🇪 Germany (Berlin, Munich, Hamburg, Frankfurt)
- 🇵🇱 Poland (Warsaw, Krakow, Wroclaw)
- 🇵🇹 Portugal (Lisbon, Porto)
- 🇪🇸 Spain (Madrid, Barcelona, Valencia)
- 🇳🇱 Netherlands (Amsterdam, Rotterdam, Utrecht)

## 🔍 Job Sources (30+ total)

- **LinkedIn** (all 12 countries)
- **Glassdoor** (6 European countries) ✨ NEW
- **EuroJobs** (pan-European) ✨ NEW
- **Indeed** (Austria + more coming)
- **StepStone.de** (Germany)
- **job.am** (Armenia)
- **vacanciesiniraq.com** (Iraq)
- **UNjobs.org** (UN & international organizations)
- **13 Telegram channels** (regional job boards)

## 🤖 How It Works

1. **Scrapes** job listings from multiple sources
2. **Filters** for English-language posts only
3. **Scores** each job against your resume skills (Cisco, CCNA, BGP, etc.)
4. **Detects** visa sponsorship status automatically
5. **Sends** high-match jobs (≥75%) to your Telegram
6. **Generates** PDF cover letters on request (inline button)

## 📅 Schedule

- **Full scans**: 09:00 & 18:00 Tehran time (daily)
- **Button processing**: Every 30 minutes
- **Auto-commit**: State files updated after each run

## 📝 State Files

- `seen.json`: Tracks processed jobs (45-day retention)
- `jobs.json`: Stores job details for button callbacks
- `state.json`: Telegram update offset
- `resume.txt`: Your skills profile (edit this!)

## 🛠️ Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export BOT_TOKEN="your_bot_token"
export CHAT_ID="your_chat_id"

# Run once
python bot.py

# Process callbacks only (no scan)
export CALLBACK_ONLY=1
python bot.py
```

## 📊 Sample Telegram Message

```
🎯 Senior Network Engineer — match 92%
🏢 Cisco Systems | 📍 Munich, Germany | 🌐 Indeed.de
🌍 International | ✅ Visa Sponsorship Available
🧩 cisco, ccnp, bgp, ospf, routing, switching
📝 We are seeking an experienced Network Engineer...
🔗 https://indeed.de/job/...

[📝 Cover letter] [❌ Dismiss]
```

## 🔧 Customization

**Add more keywords**: Edit `KEYWORDS` list in `bot.py`

**Change match threshold**: Modify `MATCH_THRESHOLD` (default: 75)

**Adjust delays**: Change `DELAY` (default: 7 seconds)

**Add skills**: Update `SKILLS` list for better matching

## 📈 Version History

- **v9.0** (Current): European countries, visa detection, enhanced language filtering
- **v8.2**: LinkedIn rate limiting, improved English detection
- **v8.0**: Multi-source integration, Telegram channels

## 📄 License

MIT License - Use freely for personal job search automation.

## 🙏 Credits

Built for network engineers seeking international opportunities.

---

**Note**: This bot respects website terms of service and implements polite rate limiting. Use responsibly.
