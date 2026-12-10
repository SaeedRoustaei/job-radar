# Job Radar - Changelog

## Version 9.2 - Personalization & Source Expansion

### 👤 Personalized for Saeed Roustaei's Profile
Updated search keywords and skills based on 8+ years experience in:
- **Cisco ACI & VXLAN/EVPN**: Multi-Site fabric operations
- **Data Center**: 8+ data centers, 2000+ VMs managed
- **Nexus Switching**: 9000, 7000, 5000, 2000 series
- **Network Security**: FortiGate, Palo Alto, Cisco Firepower
- **Automation**: Python scripting for network tasks
- **Monitoring**: SolarWinds for capacity planning

### 🔑 Updated Keywords
**LinkedIn searches now target**:
- "data center network engineer"
- "cisco aci engineer"
- "network engineer nexus"
- "senior network engineer"

**General keywords added** (11 new):
- data center, datacenter, nexus, spine-leaf, evpn, fabric
- fortigate, firepower, palo alto
- automation, python network, solarwinds

### 🎯 Updated Skills List (~40 skills)
Completely rewritten to match CV:
- Cisco ACI, APIC, Nexus Dashboard
- VXLAN, EVPN, MP-BGP EVPN, Spine-Leaf
- Nexus 9000/7000/5000/2000
- FortiGate HA, VDOM, Service Graph
- Palo Alto, Cisco Firepower/FTD
- Python automation, SolarWinds
- Data center operations, incident management

### 🌐 New Job Sources Added

**Glassdoor** (European countries):
- Germany, Austria, Netherlands, Spain, Portugal, Poland
- Searches: "network engineer", "senior network engineer"

**EuroJobs.com** (pan-European):
- "network engineer", "data center engineer"
- Covers all European target countries

### 🛡️ Indeed Anti-Block Improvements
- **Enhanced HTTP headers**: Browser-like User-Agent, Accept headers, Referer
- **Reduced scope**: Only searches Austria (at) until other domains verified
- **Keywords optimized**: "network engineer", "senior network engineer", "data center engineer"

### ⏱️ Rate Limiting Adjustments
- **LinkedIn delay**: 7s → 10s (reduce 429 errors)
- **LinkedIn pause on 429**: 70s → 90s
- Maintains politeness across all sources

### 📄 Resume Updated
- Updated `resume.txt` with Saeed's complete profile
- 8+ years MCI + SEP experience
- Specialized data center & ACI expertise

### 📊 Current Source Count: 30+ sources
- LinkedIn: 12 countries
- Indeed: 1 working domain (Austria), 11 disabled temporarily
- Glassdoor: 6 European countries
- EuroJobs: pan-European
- StepStone.de: Germany
- Job boards: job.am, vacanciesiniraq.com, UNjobs
- Telegram: 18 channels

---

## Version 9.1 - Operational Fixes

### 🐛 Bug Fixes
- Fixed rate limiting issues on LinkedIn
- Improved error handling for blocked domains
- Enhanced duplicate prevention

---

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
