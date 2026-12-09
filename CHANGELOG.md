# Job Radar - Changelog

## Version 9.0 - Major Update

### 🌍 New Countries Added
Added 6 European countries to the search scope:
- **Austria** (Vienna, Salzburg, Graz, Linz, Innsbruck)
- **Germany** (Berlin, Munich, Hamburg, Frankfurt, Cologne, Stuttgart, etc.)
- **Poland** (Warsaw, Krakow, Wroclaw, Poznan, Gdansk, etc.)
- **Portugal** (Lisbon, Porto, Braga, Coimbra)
- **Spain** (Madrid, Barcelona, Valencia, Seville, Malaga, etc.)
- **Netherlands** (Amsterdam, Rotterdam, The Hague, Utrecht, Eindhoven, etc.)

### 🔍 Enhanced Language Detection
Improved English-only filtering with:
- **Non-Latin script detection**: Automatically rejects Cyrillic, Arabic, Armenian, and Georgian scripts
- **Blacklist for non-English words**: Turkish, Russian, Arabic, and Armenian common words are filtered out
- **Stricter validation**: Better detection of local-language job posts that appear in English format

### ✈️ Visa Sponsorship Detection
New feature that automatically detects and displays visa sponsorship status:
- **✅ Visa Sponsorship Available**: Job clearly mentions visa support
- **❌ No Visa Sponsorship**: Job requires existing work authorization
- **❓ Visa Status Unknown**: No mention in the job description

Detection patterns include:
- Positive: "visa sponsorship available", "we sponsor work visas", "relocation package"
- Negative: "must have valid work permit", "no visa sponsorship", "work authorization required"

### 🌐 New Job Sources Added

#### Indeed Integration
- Indeed.de (Germany)
- Indeed.at (Austria)
- Indeed.nl (Netherlands)
- Indeed.es (Spain)
- Indeed.pt (Portugal)
- Indeed.pl (Poland)
- Indeed.com (Turkey, Iraq, Armenia, Azerbaijan, Uzbekistan, Tajikistan)

#### StepStone.de (Germany)
- Additional specialized source for German market
- Searches in both English and German ("Netzwerk engineer", "network engineer")

### 📋 All Active Sources (28 sources total)

**LinkedIn** (12 countries):
- Iraq, Tajikistan, Armenia, Turkey, Uzbekistan, Azerbaijan
- Austria, Germany, Poland, Portugal, Spain, Netherlands

**Indeed** (12 country domains)

**Job Boards**:
- job.am (Armenia)
- vacanciesiniraq.com (Iraq)
- StepStone.de (Germany)
- UNjobs.org (Tajikistan, Uzbekistan)

**Telegram Channels** (13 channels):
- Armenia: jobs_inarmenia, bestjobinarmenia, JobBroadcast, jobsarm
- Azerbaijan: Rabota_Az, vakansiyam_az
- Iraq: awezajobs, allkurdistanjobs
- Turkey: eleman_arayanlar, istanbul_jobs_isilanlari, jobsintr
- Uzbekistan: uzdev_jobs, uzjobsuz, linkedinjobsuzbekistan, itvacancykz
- Tajikistan: usembassydushanbe

### 🔧 Technical Improvements

**Better Rate Limiting**:
- 7-second delays between requests
- 70-second pause on HTTP 429 errors with retry logic
- Prevents blocking from job boards

**Enhanced Telegram Messages**:
- Visa sponsorship status displayed prominently
- Company type (International 🌍 / Local 🏠 / Unknown ❔)
- Match percentage and matched skills
- Job snippet preview

### 📊 Statistics Tracked
- Non-English ads rejected
- Below match threshold
- LinkedIn ads without description
- Proposals sent

### 🚀 Deployment
Runs automatically on GitHub Actions:
- **Full scans**: 9:00 AM and 6:00 PM Tehran time (daily)
- **Button processing**: Every 30 minutes
- Auto-commits state files (seen.json, jobs.json, state.json)

---

## Migration Notes

**No Breaking Changes**: This update is backward compatible with v8.2

**New Dependencies**: None - uses existing requirements.txt

**Configuration Required**:
- Same environment variables: `BOT_TOKEN`, `CHAT_ID`
- Same state files: `seen.json`, `jobs.json`, `state.json`, `resume.txt`

---

## Future Enhancements (Suggested)

1. **External API for Visa Data**: Integration with H1B databases or company policies
2. **Salary Range Detection**: Extract and display salary information
3. **Remote Work Detection**: Flag fully remote positions
4. **Email Notifications**: Alternative to Telegram for job alerts
5. **Web Dashboard**: View all matched jobs in a web interface
