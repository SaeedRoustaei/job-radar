# -*- coding: utf-8 -*-
"""
Job Radar v8.2 — ENGLISH networking jobs in Iraq, Tajikistan,
Armenia, Turkey, Uzbekistan & Azerbaijan.

Fixes in this version:
- Language check now runs AFTER the full LinkedIn description is fetched
  (before, title-only ads were wrongly rejected as non-English)
- English detection is gentler on short texts (titles) and knows
  common job-domain words
- LinkedIn rate limiting handled: 7s between requests + one retry
  after a 70s pause on HTTP 429

Secrets: BOT_TOKEN, CHAT_ID
Repo files: resume.txt
State files (auto-committed): seen.json, jobs.json, state.json
"""

import json
import hashlib
import html
import os
import re
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin, quote, urlsplit, urlunsplit, parse_qsl, urlencode

import requests
from bs4 import BeautifulSoup
from fpdf import FPDF

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")
CALLBACK_ONLY = os.environ.get("CALLBACK_ONLY") == "1"

SEEN_FILE = "seen.json"
JOBS_FILE = "jobs.json"
STATE_FILE = "state.json"
RESUME_TXT = "resume.txt"

STATE_DAYS = 45
REQUEST_TIMEOUT = 30
DELAY = 10             # polite gap between LinkedIn hits (increased from 7)
RATE_LIMIT_PAUSE = 90  # wait after an HTTP 429, then retry once (increased from 70)

MATCH_THRESHOLD = 75   # show ads scoring >= this

SIGNATURE = (
    "Saeed Roustaei\n"
    "Email: saeedrs71@gmail.com\n"
    "Phone: +98 919 224 0209\n"
    "LinkedIn: https://www.linkedin.com/in/saeed-rouataei/"
)

# English job-title keywords used to FIND candidate ads
KEYWORDS = [
    "it administrator", "it admin", "system administrator", "systems administrator", "network operations", "data centre", "network engineer", "network administrator", "network admin",
    "network specialist", "network technician", "networking",
    "noc engineer", "noc", "system engineer", "systems engineer",
    "infrastructure engineer", "routing", "switching", "cisco",
    "aci", "vxlan", "ospf", "bgp", "vlan", "stp", "ccna", "ccnp",
    "ccie", "sd-wan", "firewall", "it specialist", "it engineer",
    "telecom engineer", "data center", "datacenter", "nexus",
    "spine-leaf", "evpn", "fabric", "fortigate", "firepower",
    "palo alto", "automation", "python network", "solarwinds",
]

# resume skills used for MATCH SCORING (based on Saeed's CV)
SKILLS = [
    # Core expertise
    "cisco aci", "aci", "vxlan", "evpn", "vxlan/evpn", "spine-leaf",
    "nexus 9000", "nexus 7000", "nexus 5000", "nexus 2000", "nexus",
    "nexus dashboard", "apic", "cisco apic",
    # Routing & Switching
    "bgp", "ospf", "eigrp", "mp-bgp", "bgp evpn", "routing", "switching",
    "cisco catalyst", "catalyst", "wan", "ipsec", "gre", "ipsec-over-gre",
    "vlan", "svi", "stp", "vpc", "vdc", "fabricpath",
    # Security
    "fortigate", "firepower", "ftd", "palo alto", "firewall",
    "service graph", "pbr", "policy-based routing", "vdom",
    "checkpoint", "asa", "traffic steering",
    # Automation & Monitoring
    "python", "automation", "network automation", "solarwinds",
    "ansible", "netconf", "restconf", "api",
    # Data Center
    "data center", "datacenter", "multi-site", "fabric", "underlay",
    "overlay", "vtep", "border gateway", "spine", "leaf",
    # Certifications & Protocols
    "cisco", "ccna", "ccnp", "ccie", "sd-wan", "sdn", "mpls",
    "qos", "vpn", "tcp/ip", "dns", "dhcp", "cdp", "lldp",
    # Additional
    "vmware", "vsphere", "vcenter", "load balancing", "f5",
    "wireshark", "monitoring", "zabbix", "nagios", "capacity planning",
    "troubleshooting", "incident management", "configuration management",
    "linux", "windows server", "migration", "phased migration",
]

# common English words — a real English ad uses these constantly
EN_WORDS = {
    "the", "and", "for", "with", "our", "you", "your", "will", "we",
    "are", "is", "of", "in", "to", "a", "an", "as", "at", "on", "be",
    "have", "has", "experience", "team", "work", "working", "candidate",
    "must", "required", "requirements", "skills", "years", "company",
    "job", "position", "role", "apply", "please", "about", "this",
    "that", "or", "from", "by", "their", "they", "not", "but", "all",
    # job-domain words (help short texts like titles)
    "network", "engineer", "engineering", "vacancy", "vacancies",
    "salary", "office", "contract", "project", "support", "service",
    "responsibilities", "duties", "qualified", "education", "degree",
    "description", "benefits", "deadline", "location", "full-time",
    "part-time", "remote", "employer", "employees", "technical",
}

# Non-English indicators (blacklist)
NON_EN_INDICATORS = {
    # Turkish common words
    "işe", "için", "olan", "var", "yok", "ile", "çalışma", "şirket",
    "pozisyon", "başvuru", "maaş", "tecrübe", "arıyoruz", "açık",
    "işçi", "personel", "eleman", "görev", "sorumlu",
    # Russian/Cyrillic transliterations & words
    "rabota", "vakansiya", "kompaniya", "trebuetsya", "opyt", "zarplata",
    "dolzhnost", "sotrudnik", "специалист", "работа", "вакансия",
    # Arabic
    "وظيفة", "شاغر", "مطلوب", "شركة", "خبرة", "راتب",
    # Armenian
    "աշխատանք", "պաշտոն", "ընկերություն", "փորձ",
}

INTERNATIONAL_ORGS = [
    "united nations", "undp", "unicef", "unhcr", "unops", "unfpa",
    "world food programme", "wfp", "world health organization", "who ",
    "iom", "osce", "world bank", "ifc ", "ebrd", "usaid", "giz ",
    "drc ", "norwegian refugee", "nrc ", "international rescue",
    "save the children", "oxfam", "mercy corps", "acted", "embassy",
    "consulate", "delegation of the european union", "eeas",
    "ericsson", "nokia", "huawei", "cisco systems", "siemens", "zte",
    "ibm", "microsoft", "oracle", "accenture", "deloitte", "pwc",
    "kpmg", "ernst & young", "capgemini", "atos", "epam", "andersen",
    "veon", "beeline", "vodafone", "turkcell", "turk telekom",
    "ucom", "viva-mts", "asiacell", "zain", "korek", "tcell", "ucell",
    "azercell", "bakcell", "nar (a1 telekom)",
    "iata", "maersk", "dhl", "grant thornton",
]

ALLOWED_COUNTRIES = [
    "Iraq", "Tajikistan", "Armenia", "Turkey", "Uzbekistan", "Azerbaijan",
    "Austria", "Germany", "Poland", "Portugal", "Spain", "Netherlands",
]
CITY_GROUPS = {
    'Iraq': [
    "baghdad", "erbil", "arbil", "hewler", "basra", "basrah", "mosul",
    "sulaymaniyah", "sulaimani", "slemani", "kirkuk", "najaf", "karbala",
    "duhok",
    ], 'Tajikistan': ["dushanbe", "khujand", "bokhtar", "khorog", "istaravshan",
    ], 'Armenia': [
    "yerevan", "erevan", "gyumri", "vanadzor",
    ], 'Turkey': [
    "istanbul", "ankara", "izmir", "bursa", "antalya", "adana", "konya",
    "gaziantep", "kayseri", "gebze",
    ], 'Uzbekistan': [
    "tashkent", "toshkent", "samarkand", "samarqand", "bukhara",
    "namangan", "andijan", "nukus", "termez",
    ], 'Azerbaijan': [
    "baku", "baki", "sumqayit", "sumgait", "ganja", "ganca",
    "lankaran", "sheki", "saki", "mingachevir", "nakhchivan",
    ], 'Austria': [
    "vienna", "wien", "salzburg", "graz", "linz", "innsbruck",
    ], 'Germany': [
    "berlin", "munich", "münchen", "hamburg", "frankfurt", "cologne",
    "köln", "stuttgart", "düsseldorf", "dortmund", "essen", "leipzig",
    "bremen", "dresden", "hannover", "nuremberg", "nürnberg",
    ], 'Poland': [
    "warsaw", "warszawa", "krakow", "kraków", "wroclaw", "wrocław",
    "poznan", "poznań", "gdansk", "gdańsk", "szczecin", "bydgoszcz",
    "lublin", "katowice", "lodz", "łódź",
    ], 'Portugal': [
    "lisbon", "lisboa", "porto", "braga", "coimbra", "funchal",
    "amadora", "almada",
    ], 'Spain': [
    "madrid", "barcelona", "valencia", "seville", "sevilla", "zaragoza",
    "málaga", "malaga", "murcia", "palma", "bilbao", "alicante",
    ], 'Netherlands': [
    "amsterdam", "rotterdam", "the hague", "den haag", "utrecht",
    "eindhoven", "groningen", "tilburg", "almere", "breda",
    ]
}
ALLOWED_CITIES = [city for cities in CITY_GROUPS.values() for city in cities]

KEYWORD_RE = re.compile(
    "|".join(r"\b" + re.escape(k) + r"\b" for k in KEYWORDS),
    re.IGNORECASE,
)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en",
})

LINKEDIN_LOCATIONS = [
    "Iraq", "Tajikistan", "Armenia", "Turkey", "Uzbekistan", "Azerbaijan",
    "Austria", "Germany", "Poland", "Portugal", "Spain", "Netherlands",
]
# LinkedIn search keywords - optimized for Saeed's profile (Data Center/ACI focus)
LINKEDIN_KEYWORDS = [
    "data center network engineer",
    "network engineer", "noc engineer", "IT administrator",
]

TG_CHANNELS = [
    # Armenia
    {"slug": "jobs_inarmenia",           "country": "Armenia"},
    {"slug": "bestjobinarmenia",         "country": "Armenia"},
    {"slug": "JobBroadcast",             "country": "Armenia"},
    {"slug": "jobsarm",                  "country": "Armenia"},
    # Azerbaijan
    {"slug": "Rabota_Az",                "country": "Azerbaijan"},
    {"slug": "vakansiyam_az",            "country": "Azerbaijan"},
    # Iraq
    {"slug": "awezajobs",                "country": "Iraq"},
    {"slug": "allkurdistanjobs",         "country": "Iraq"},
    # Turkey
    {"slug": "eleman_arayanlar",         "country": "Turkey"},
    {"slug": "istanbul_jobs_isilanlari", "country": "Turkey"},
    {"slug": "jobsintr",                 "country": "Turkey"},
    # Uzbekistan
    {"slug": "uzdev_jobs",               "country": "Uzbekistan"},
    {"slug": "uzjobsuz",                 "country": "Uzbekistan"},
    {"slug": "linkedinjobsuzbekistan",   "country": "Uzbekistan"},
    {"slug": "workintj",                "country": "Tajikistan"},
    # Tajikistan (US Embassy — English-language vacancies in Dushanbe)
    {"slug": "usembassydushanbe",        "country": "Tajikistan"},
]


# ================================================================ helpers
def clean(text):
    return re.sub(r"\s+", " ", (text or "")).strip()


def stable_link(url):
    return url.strip()  # Preserve the actual application URL, including opaque query values.


def link_key(url):
    parts = urlsplit(url)
    pairs = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith('utm_') and k.lower() not in {'trackingid', 'trk', 'refid'}]
    host = (parts.hostname or '').removeprefix('www.')
    if host == 'linkedin.com' or host.endswith('.linkedin.com'):
        m = re.search(r'/jobs/view/(?:[^/]*-)?(\d+)/?$', parts.path)
        ident = m[1] if m else dict(pairs).get('currentJobId', '')
        if ident.isdigit():
            return 'https://www.linkedin.com/jobs/view/' + ident
    if re.search(r'(^|\.)indeed\.[a-z.]+$', host):
        for field in ('jk','vjk'):
            if dict(pairs).get(field):
                return 'https://indeed.com/viewjob?jk=' + dict(pairs)[field]
    if host == 't.me':
        return 'https://t.me/' + parts.path.removeprefix('/s/').strip('/').lower()
    return urlunsplit(('https', host, parts.path.rstrip('/'), urlencode(sorted(pairs)), ''))


def job_id(link):
    return hashlib.md5(link.encode()).hexdigest()[:10]


def is_english(text):
    """
    STRICT English detection - rejects any non-English content.
    - >=90% of the letters must be plain ASCII (stricter threshold)
    - enough common English words must appear
    - check for non-English indicators (blacklist)
    - detect non-Latin scripts
    """
    if not text or len(text) < 8:
        return False
    
    # Check for non-Latin scripts (Cyrillic, Arabic, Armenian, Georgian, etc.)
    for char in text:
        code = ord(char)
        # Cyrillic: 0x0400-0x04FF
        # Arabic: 0x0600-0x06FF
        # Armenian: 0x0530-0x058F
        # Georgian: 0x10A0-0x10FF
        if (0x0400 <= code <= 0x04FF or 0x0600 <= code <= 0x06FF or
            0x0530 <= code <= 0x058F or 0x10A0 <= code <= 0x10FF):
            return False
    
    # Check for non-English indicators (more aggressive)
    text_lower = text.lower()
    for indicator in NON_EN_INDICATORS:
        if re.search(r'\b' + re.escape(indicator) + r'\b', text_lower):
            return False
    
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return False
    ascii_letters = [c for c in letters if c.isascii()]
    # STRICTER: 90% ASCII required (was 85%)
    if len(ascii_letters) / len(letters) < 0.90:
        return False
    
    words = re.findall(r"[a-z']+", text_lower)
    hits = sum(1 for w in words if w in EN_WORDS)
    # STRICTER: require more English words, but reasonable for job titles
    # long texts: need 8 hits; medium texts: 5 hits; short texts (titles): 2-3 hits
    if len(words) > 60:
        needed = 8
    elif len(words) > 30:
        needed = 5
    elif len(words) > 15:
        needed = 3
    else:
        needed = 2  # very short titles (8-15 words) need at least 2 English words
    return hits >= needed


def detect_visa_sponsorship(text):
    """
    Detect visa sponsorship status from job description.
    Returns: 'yes', 'no', or 'unknown'
    """
    if not text:
        return 'unknown'
    
    text_lower = text.lower()
    
    # Positive indicators
    visa_yes_patterns = [
        r"visa sponsor(ship)? (available|provided|offered|included)",
        r"we (sponsor|provide|offer) (work )?visa",
        r"relocation (package|assistance|support).{0,30}visa",
        r"work permit.{0,20}(provided|sponsored|arranged|support)",
        r"(provide|offer).{0,20}work permit",
        r"sponsorship available",
        r"visa support",
        r"can sponsor",
        r"willing to sponsor",
        r"employer sponsored visa",
    ]
    
    # Negative indicators
    visa_no_patterns = [
        r"no visa sponsor(ship)?",
        r"must (have|be).{0,20}(valid )?(work permit|authorization|visa|authorized)",
        r"(valid )?(work permit|authorization).{0,20}required",
        r"already (authorized|eligible) to work",
        r"legally (authorized|entitled) to work",
        r"right to work.{0,20}required",
        r"(must|need to|should) be authorized to work",
        r"cannot sponsor",
        r"no sponsorship",
        r"sponsorship not available",
    ]
    
    for pattern in visa_yes_patterns:
        if re.search(pattern, text_lower):
            return 'yes'
    
    for pattern in visa_no_patterns:
        if re.search(pattern, text_lower):
            return 'no'
    
    return 'unknown'


def location_allowed(location):
    low = (location or "").lower()
    if not low:
        return False
    tokens = [t.strip() for t in re.split(r"[,،]", low)]
    if any(t in {c.lower() for c in ALLOWED_COUNTRIES} for t in tokens):
        return True
    return any(re.search(r'\b' + re.escape(city) + r'\b', low) for city in ALLOWED_CITIES)


def company_type(job):
    hay = f"{job.get('company', '')} {job.get('snippet', '')[:600]}".lower()
    for org in INTERNATIONAL_ORGS:
        if org.lower() in hay:
            return "🌍 بین‌المللی"
    if job.get("source", "").startswith("UNjobs"):
        return "🌍 بین‌المللی"
    if job.get("company"):
        return "🏠 محلی"
    return "❔ نامشخص"


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)


# ================================================================ resume & scoring
def load_resume():
    try:
        with open(RESUME_TXT, "r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return ""


def resume_skills(resume_text):
    low = resume_text.lower()
    return {skill for skill in SKILLS if skill in low}


def score_job(job, my_skills):
    """0-100 match between the ad (title + text) and the resume's skills."""
    text = f"{job['title']} {job.get('snippet', '')} {job.get('company', '')}".lower()
    matched = [s for s in my_skills if s in text]
    score = 40                                   # title already keyword-matched
    score += min(55, 11 * len(matched))          # skills overlap
    return min(100, score), matched


def make_cover_letter(job, matched):
    title = job["title"]
    company = job.get("company") or "your organization"
    skills = ", ".join(sorted(matched)[:6]) if matched else \
        "network design, routing & switching, and troubleshooting"
    return (
        f"Cover Letter\n"
        f"{'=' * 60}\n\n"
        f"Dear Hiring Team,\n\n"
        f"I am writing to apply for the position of {title} at {company}. "
        f"With hands-on experience in {skills}, I believe my background aligns "
        f"well with the requirements of this role.\n\n"
        f"In my current work I design, implement and troubleshoot enterprise "
        f"networks, and I am comfortable working with international teams and "
        f"standards-based documentation. I would welcome the opportunity to "
        f"discuss how I can contribute to your team.\n\n"
        f"Thank you for your time and consideration.\n\n"
        f"{SIGNATURE}"
    )


def make_cover_pdf(text):
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Cover Letter", ln=1)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, 22, 200, 22)
    pdf.ln(6)
    pdf.set_font("Helvetica", size=11)
    safe = text.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 6, safe)
    return bytes(pdf.output())


# ================================================================ sources
def linkedin_job_details(link):
    m = re.search(r'/jobs/view/(\d+)$', link_key(link))
    if not m:
        return ""
    url = f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{m.group(1)}"
    try:
        resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception:
        return ""
    soup = BeautifulSoup(resp.text, "html.parser")
    desc = soup.select_one("div.show-more-less-html__markup")
    if not desc:
        return ""
    return desc.get_text('\n', strip=True)


def get_with_retry(url):
    """GET that pauses and retries once on HTTP 429 (rate limit)."""
    for attempt in (1, 2):
        try:
            resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            return resp
        except requests.exceptions.HTTPError as exc:
            if (exc.response is not None and exc.response.status_code == 429
                    and attempt == 1):
                print("[!] 429 rate limited — waiting "
                      f"{RATE_LIMIT_PAUSE}s, then retrying…")
                time.sleep(RATE_LIMIT_PAUSE)
                continue
            raise
    return None


def linkedin_search(keyword, location):
    url = (
        "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
        f"?keywords={quote(keyword)}&location={quote(location)}&start=0"
    )
    jobs = []
    try:
        resp = get_with_retry(url)
        if resp is None:
            print(f"[!] LinkedIn {location} / '{keyword}': failed after retry")
            return jobs
    except Exception as exc:
        print(f"[!] LinkedIn {location} / '{keyword}': {exc}")
        return jobs
    soup = BeautifulSoup(resp.text, "html.parser")
    for card in soup.select("div.base-card"):
        a = card.select_one("a.base-card__full-link")
        title_el = card.select_one("h3.base-search-card__title")
        company_el = card.select_one("h4.base-search-card__subtitle")
        loc_el = card.select_one("span.job-search-card__location")
        if not a or not title_el:
            continue
        loc = clean(loc_el.get_text()) if loc_el else location
        if not location_allowed(loc):
            continue
        jobs.append({
            "title": clean(title_el.get_text()),
            "link": stable_link(urljoin(url, a.get("href", ""))),
            "company": clean(company_el.get_text()) if company_el else "",
            "location": loc,
            "source": "LinkedIn",
            "snippet": "",
        })
    print(f"[+] LinkedIn {location} / '{keyword}': {len(jobs)} (location OK)")
    return jobs


def generic_board(url, source, country, link_contains):
    jobs = []
    try:
        resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] {source}: {exc}")
        return jobs
    soup = BeautifulSoup(resp.text, "html.parser")
    seen = set()
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if link_contains not in href:
            continue
        title = clean(anchor.get_text(" ", strip=True))
        if not title or len(title) < 3 or len(title) > 120:
            continue
        if not KEYWORD_RE.search(title):
            continue
        link = stable_link(urljoin(url, href))
        if link in seen:
            continue
        seen.add(link)
        jobs.append({"title": title, "link": link, "company": "",
                     "location": country, "source": source, "snippet": ""})
    print(f"[+] {source}: {len(jobs)}")
    return jobs


def vacancies_in_iraq(query):
    url = f"https://vacanciesiniraq.com/?s={quote(query)}"
    jobs = []
    try:
        resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] vacanciesiniraq '{query}': {exc}")
        return jobs
    soup = BeautifulSoup(resp.text, "html.parser")
    seen = set()
    for anchor in soup.find_all("a", href=True):
        title = clean(anchor.get_text(" ", strip=True))
        if not title or len(title) < 4 or len(title) > 120:
            continue
        if not KEYWORD_RE.search(title):
            continue
        link = stable_link(urljoin(url, anchor["href"].strip()))
        if link in seen or link.rstrip("/") == "https://vacanciesiniraq.com":
            continue
        seen.add(link)
        jobs.append({"title": title, "link": link, "company": "",
                     "location": "Iraq", "source": "VacanciesInIraq", "snippet": ""})
    print(f"[+] vacanciesiniraq '{query}': {len(jobs)}")
    return jobs


def unjobs_station(path, label):
    """UN & international-org vacancies for one duty station page."""
    url = f"https://unjobs.org{path}"
    jobs = []
    try:
        resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] unjobs {label}: {exc}")
        return jobs
    soup = BeautifulSoup(resp.text, "html.parser")
    seen = set()
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        if "/vacancies/" not in href:
            continue
        title = clean(anchor.get_text(" ", strip=True))
        if not title or len(title) < 4 or len(title) > 150:
            continue
        if not KEYWORD_RE.search(title):
            continue
        link = stable_link(urljoin(url, href))
        if link in seen:
            continue
        seen.add(link)
        jobs.append({
            "title": title, "link": link, "company": "",
            "location": label,
            "source": "UNjobs", "snippet": "UN / international organization vacancy",
        })
    print(f"[+] UNjobs {label}: {len(jobs)}")
    return jobs


def telegram_channel(channel):
    url = f"https://t.me/s/{channel['slug']}"
    jobs = []
    try:
        resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] TG @{channel['slug']}: {exc}")
        return jobs
    soup = BeautifulSoup(resp.text, "html.parser")
    for msg in soup.select(".tgme_widget_message"):
        text_el = msg.select_one(".tgme_widget_message_text")
        if not text_el:
            continue
        text = text_el.get_text('\n', strip=True)
        if len(text) < 10 or not KEYWORD_RE.search(text):
            continue
        date_el = msg.select_one("a.tgme_widget_message_date")
        if not date_el:
            continue
        link = stable_link(urljoin(url, date_el.get("href", "")))
        if link.rstrip("/") == url:
            continue
        first_line = clean(text).split('. ')[0][:90]
        jobs.append({
            "title": first_line or "Telegram job post",
            "link": link, "company": "",
            "location": channel["country"],
            "source": f"TG @{channel['slug']}",
            "snippet": text,
        })
    print(f"[+] TG @{channel['slug']}: {len(jobs)}")
    return jobs


def indeed_search(keyword, location, country_code):
    """
    Search Indeed for jobs.
    country_code examples: 'de' for Germany, 'at' for Austria, etc.
    """
    base_url = f"https://{country_code}.indeed.com"
    url = f"{base_url}/jobs?q={quote(keyword)}&l={quote(location)}"
    jobs = []
    
    # Enhanced headers to avoid 403 blocks
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "Referer": base_url,
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
    
    try:
        resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] Indeed.{country_code} {location} / '{keyword}': {exc}")
        return jobs
    
    soup = BeautifulSoup(resp.text, "html.parser")
    # Indeed uses various card selectors
    cards = soup.select("div.job_seen_beacon") or soup.select("div.jobsearch-SerpJobCard")
    
    for card in cards:
        title_el = card.select_one("h2.jobTitle span") or card.select_one("a.jobtitle")
        company_el = card.select_one("span.companyName") or card.select_one("span.company")
        loc_el = card.select_one("div.companyLocation") or card.select_one("span.location")
        link_el = card.select_one("h2.jobTitle a") or card.select_one("a.jobtitle")
        snippet_el = card.select_one("div.job-snippet") or card.select_one("div.summary")
        
        if not title_el or not link_el:
            continue
        
        title = clean(title_el.get_text())
        if not KEYWORD_RE.search(title):
            continue
        
        link = stable_link(urljoin(base_url, link_el.get("href", "")))
        loc = clean(loc_el.get_text()) if loc_el else location
        
        if not location_allowed(loc):
            continue
        
        jobs.append({
            "title": title,
            "link": link,
            "company": clean(company_el.get_text()) if company_el else "",
            "location": loc,
            "source": f"Indeed.{country_code}",
            "snippet": clean(snippet_el.get_text()) if snippet_el else "",
        })
    
    print(f"[+] Indeed.{country_code} {location} / '{keyword}': {len(jobs)}")
    return jobs


def stepstone_search(keyword, location):
    """
    Search StepStone.de (Germany) for jobs.
    """
    url = f"https://www.stepstone.de/5/ergebnisListe.html?stf={quote(keyword)}&of={quote(location)}"
    jobs = []
    try:
        resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] StepStone.de {location} / '{keyword}': {exc}")
        return jobs
    
    soup = BeautifulSoup(resp.text, "html.parser")
    for card in soup.select("article[data-at='job-item']"):
        title_el = card.select_one("a[data-at='job-item-title']") or card.select_one("h2 a")
        company_el = card.select_one("a[data-at='job-item-company-name']") or card.select_one(".company-name")
        loc_el = card.select_one("li[data-at='job-item-location']") or card.select_one(".location")
        
        if not title_el:
            continue
        
        title = clean(title_el.get_text())
        if not KEYWORD_RE.search(title):
            continue
        
        link = stable_link(urljoin(url, title_el.get("href", "")))
        loc = clean(loc_el.get_text()) if loc_el else location
        
        if not location_allowed(loc):
            continue
        
        jobs.append({
            "title": title,
            "link": link,
            "company": clean(company_el.get_text()) if company_el else "",
            "location": loc,
            "source": "StepStone.de",
            "snippet": "",
        })
    
    print(f"[+] StepStone.de {location} / '{keyword}': {len(jobs)}")
    return jobs


def glassdoor_search(keyword, location):
    """
    Search Glassdoor for jobs in Europe.
    """
    url = f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={quote(keyword)}&locT=N&locId=&locKeyword={quote(location)}"
    jobs = []
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    
    try:
        resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] Glassdoor {location} / '{keyword}': {exc}")
        return jobs
    
    soup = BeautifulSoup(resp.text, "html.parser")
    for card in soup.select("li[data-test='jobListing']") or soup.select("article.job-search-card"):
        title_el = card.select_one("a[data-test='job-link']") or card.select_one("a.jobLink")
        company_el = card.select_one("div[data-test='employer-name']") or card.select_one(".employer-name")
        loc_el = card.select_one("div[data-test='emp-location']") or card.select_one(".location")
        
        if not title_el:
            continue
        
        title = clean(title_el.get_text())
        if not KEYWORD_RE.search(title):
            continue
        
        link = stable_link(urljoin("https://www.glassdoor.com", title_el.get("href", "")))
        loc = clean(loc_el.get_text()) if loc_el else location
        
        if not location_allowed(loc):
            continue
        
        jobs.append({
            "title": title,
            "link": link,
            "company": clean(company_el.get_text()) if company_el else "",
            "location": loc,
            "source": "Glassdoor",
            "snippet": "",
        })
    
    print(f"[+] Glassdoor {location} / '{keyword}': {len(jobs)}")
    return jobs


def eurojobs_search(keyword):
    """
    Search EuroJobs.com - pan-European job board.
    """
    url = f"https://www.eurojobs.com/jobs/{quote(keyword)}"
    jobs = []
    
    try:
        resp = SESSION.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
    except Exception as exc:
        print(f"[!] EuroJobs / '{keyword}': {exc}")
        return jobs
    
    soup = BeautifulSoup(resp.text, "html.parser")
    for card in soup.select("div.job-item") or soup.select("article.job"):
        title_el = card.select_one("h3 a") or card.select_one("a.job-title")
        company_el = card.select_one("span.company") or card.select_one(".employer")
        loc_el = card.select_one("span.location") or card.select_one(".job-location")
        
        if not title_el:
            continue
        
        title = clean(title_el.get_text())
        if not KEYWORD_RE.search(title):
            continue
        
        link = stable_link(urljoin(url, title_el.get("href", "")))
        loc = clean(loc_el.get_text()) if loc_el else ""
        
        # Only keep jobs in allowed countries
        if not location_allowed(loc):
            continue
        
        jobs.append({
            "title": title,
            "link": link,
            "company": clean(company_el.get_text()) if company_el else "",
            "location": loc or "Europe",
            "source": "EuroJobs",
            "snippet": "",
        })
    
    print(f"[+] EuroJobs / '{keyword}': {len(jobs)}")
    return jobs


def collect_all():
    jobs = {}
    
    # LinkedIn searches (original + new European countries)
    for loc in LINKEDIN_LOCATIONS:
        for kw in LINKEDIN_KEYWORDS:
            for job in linkedin_search(kw, loc):
                jobs[job["link"]] = job
            time.sleep(DELAY)
    
    # Indeed searches for working countries only
    indeed_configs = [
        # European countries that work
        ("Austria", "at"),
        # Add more as we verify they work
    ]
    
    for location, country_code in indeed_configs:
        for kw in ["network engineer", "senior network engineer", "data center engineer"]:
            for job in indeed_search(kw, location, country_code):
                jobs[job["link"]] = job
            time.sleep(DELAY)
    
    # StepStone.de for Germany (additional source)
    for kw in ["Netzwerk engineer", "network engineer", "cisco aci", "data center"]:
        for job in stepstone_search(kw, "Germany"):
            jobs[job["link"]] = job
        time.sleep(DELAY)
    
    # Glassdoor for European countries
    for location in ["Germany", "Austria", "Netherlands", "Spain", "Portugal", "Poland"]:
        for kw in ["network engineer", "senior network engineer"]:
            for job in glassdoor_search(kw, location):
                jobs[job["link"]] = job
            time.sleep(DELAY)
    
    # EuroJobs (pan-European job board)
    for kw in ["network engineer", "data center engineer"]:
        for job in eurojobs_search(kw):
            jobs[job["link"]] = job
        time.sleep(DELAY)
    
    # Job.am (Armenia) - existing
    for q in ["network", "network administrator"]:
        for job in generic_board(
            f"https://job.am/en/jobs/?s={quote(q)}",
            "job.am", "Armenia", "/en/job/",
        ):
            jobs[job["link"]] = job
        time.sleep(DELAY)
    
    # VacanciesInIraq - existing
    for q in ["network engineer", "network administrator"]:
        for job in vacancies_in_iraq(q):
            jobs[job["link"]] = job
        time.sleep(DELAY)
    
    # UNjobs - existing
    for job in unjobs_station("/duty_stations/dyu", "Dushanbe, Tajikistan"):
        jobs[job["link"]] = job
    for job in unjobs_station("/duty_stations/uzbekistan", "Tashkent, Uzbekistan"):
        jobs[job["link"]] = job
    time.sleep(DELAY)
    
    # Telegram channels - existing
    for channel in TG_CHANNELS:
        for job in telegram_channel(channel):
            jobs[job["link"]] = job
        time.sleep(DELAY)
    
    return list(jobs.values())


# ================================================================ telegram
def tg_api(method, payload):
    resp = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/{method}",
        json=payload, timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def send_message(text, reply_markup=None):
    payload = {
        "chat_id": CHAT_ID, "text": text,
        "parse_mode": "HTML", "disable_web_page_preview": True,
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return tg_api("sendMessage", payload)


def send_document(filename, content, caption=""):
    resp = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument",
        data={"chat_id": CHAT_ID, "caption": caption},
        files={"document": (filename, content, "application/pdf")},
        timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def edit_message(msg_id, text):
    try:
        tg_api("editMessageText", {
            "chat_id": CHAT_ID, "message_id": msg_id, "text": text,
            "parse_mode": "HTML", "disable_web_page_preview": True,
        })
    except Exception as exc:
        print(f"[!] editMessage failed: {exc}")


def process_callbacks(seen, jobs_store, state):
    offset = state.get("offset", 0)
    try:
        updates = tg_api("getUpdates", {
            "offset": offset, "timeout": 0,
            "allowed_updates": ["callback_query"],
        }).get("result", [])
    except Exception as exc:
        print(f"[!] getUpdates failed: {exc}")
        return

    handled = 0
    for upd in updates:
        offset = max(offset, upd["update_id"] + 1)
        cb = upd.get("callback_query")
        if not cb:
            continue
        data = cb.get("data", "")
        cb_id = cb["id"]
        jid = data.split(":", 1)[-1]
        job = jobs_store.get(jid)
        try:
            if job and data.startswith("cover:"):
                matched = job.get("matched", [])
                cover = make_cover_letter(job, matched)
                pdf = make_cover_pdf(cover)
                send_document(
                    "Cover_Letter.pdf", pdf,
                    caption=f"📝 Cover letter — {job['title']}",
                )
                edit_message(job["msg_id"],
                             f"📄 Cover letter sent above ✅\n\n"
                             f"<b>{html.escape(job['title'])}</b>\n"
                             f"🔗 {job['link']}")
                tg_api("answerCallbackQuery", {
                    "callback_query_id": cb_id, "text": "Cover letter ready!",
                })
                handled += 1
            elif job and data.startswith("skip:"):
                edit_message(job["msg_id"],
                             f"❌ Dismissed\n\n{html.escape(job['title'])}\n"
                             f"🔗 {job['link']}")
                tg_api("answerCallbackQuery", {
                    "callback_query_id": cb_id, "text": "Dismissed",
                })
                handled += 1
            else:
                tg_api("answerCallbackQuery", {
                    "callback_query_id": cb_id, "text": "Expired",
                })
        except Exception as exc:
            print(f"[!] callback handling failed: {exc}")
    state["offset"] = offset
    print(f"[*] callbacks handled: {handled}")


# ================================================================ deliver
def propose(job, matched, score, jobs_store):
    jid = job_id(job["link"])
    
    # Use pre-detected visa status
    visa_status = job.get('visa_status', 'unknown')
    visa_emoji = {
        'yes': "✅ Visa Sponsorship Available",
        'no': "❌ No Visa Sponsorship",
        'unknown': "❔ Visa Status Unknown"
    }[visa_status]
    
    text = (
        f"🎯 <b>{html.escape(job['title'])}</b> — match {score}٪\n"
        f"🏢 {html.escape(job.get('company') or '—')}"
        f" | 📍 {html.escape(job.get('location') or '—')}"
        f" | 🌐 {html.escape(job['source'])}\n"
        f"{company_type(job)} | {visa_emoji}\n"
        f"🧩 {html.escape(', '.join(sorted(matched)[:8]) or '—')}\n"
        f"📝 {html.escape(job.get('snippet', '')[:350])}\n"
        f"🔗 {job['link']}"
    )
    keyboard = {"inline_keyboard": [[
        {"text": "📝 Cover letter", "callback_data": f"cover:{jid}"},
        {"text": "❌ Dismiss", "callback_data": f"skip:{jid}"},
    ]]}
    sent = send_message(text, keyboard)
    job["matched"] = matched
    job["score"] = score
    job["visa_status"] = visa_status
    job["msg_id"] = sent["result"]["message_id"]
    jobs_store[jid] = job


# ================================================================ main
def main():
    if not BOT_TOKEN or not CHAT_ID:
        raise SystemExit("BOT_TOKEN / CHAT_ID secrets are missing")

    seen = load_json(SEEN_FILE, {})
    jobs_store = load_json(JOBS_FILE, {})
    state = load_json(STATE_FILE, {})

    # 1) handle button presses since the last run
    process_callbacks(seen, jobs_store, state)

    if CALLBACK_ONLY:
        save_json(JOBS_FILE, jobs_store)
        save_json(STATE_FILE, state)
        return

    # 2) full scan
    resume = load_resume()
    if not resume.strip():
        print("[!] resume.txt is empty — add your English resume to the repo")
    my_skills = resume_skills(resume)
    print(f"[*] resume skills found: {len(my_skills)}")

    now_iso = datetime.now(timezone.utc).isoformat()
    proposed, rejected_lang, below_threshold, no_desc = 0, 0, 0, 0
    for job in collect_all():
        if job["link"] in seen:
            continue

        # LinkedIn ads: fetch the FULL description FIRST, then judge language
        if job["source"] == "LinkedIn" and not job.get("snippet"):
            desc = linkedin_job_details(job["link"])
            if desc:
                job["snippet"] = desc
                time.sleep(2)
            else:
                no_desc += 1
                time.sleep(2)

        # language gate on the full text we now have
        if not is_english(f"{job['title']} {job.get('snippet', '')}"):
            seen[job["link"]] = now_iso
            rejected_lang += 1
            continue

        # Detect visa sponsorship BEFORE scoring
        visa_status = detect_visa_sponsorship(f"{job['title']} {job.get('snippet', '')}")
        
        # FILTER: Only allow 'yes' or 'unknown' visa status
        if visa_status == 'no':
            seen[job["link"]] = now_iso
            rejected_lang += 1  # count as rejected
            continue

        score, matched = score_job(job, my_skills)
        seen[job["link"]] = now_iso
        if score < MATCH_THRESHOLD:
            below_threshold += 1
            continue
        
        # Store visa status in job for propose()
        job['visa_status'] = visa_status
        try:
            propose(job, matched, score, jobs_store)
            proposed += 1
            time.sleep(0.5)
        except Exception as exc:
            print(f"[!] propose failed: {exc}")

    # 3) prune state older than STATE_DAYS
    cutoff = datetime.now(timezone.utc) - timedelta(days=STATE_DAYS)
    seen = {k: v for k, v in seen.items()
            if isinstance(v, str) and v > cutoff.isoformat()}
    jobs_store = {k: v for k, v in jobs_store.items()
                  if seen.get(v.get("link"))}

    save_json(SEEN_FILE, seen)
    save_json(JOBS_FILE, jobs_store)
    save_json(STATE_FILE, state)
    print(f"[*] non-English ads rejected: {rejected_lang}")
    print(f"[*] below match threshold: {below_threshold}")
    print(f"[*] LinkedIn ads without description: {no_desc}")
    print(f"[*] proposals sent: {proposed}")


if __name__ == "__main__":
    from radar import run
    run()
