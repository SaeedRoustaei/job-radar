"""Conservative English, role and CV gates for Job Radar 11."""
import json
import re
from langdetect import DetectorFactory, detect_langs, LangDetectException
import bot

DetectorFactory.seed = 0
FLAGS = dict(zip(bot.ALLOWED_COUNTRIES, '🇮🇶 🇹🇯 🇦🇲 🇹🇷 🇺🇿 🇦🇿 🇦🇹 🇩🇪 🇵🇱 🇵🇹 🇪🇸 🇳🇱'.split(), strict=True))


def country(location):
    loc = location.lower().replace('i\u0307','i').replace('türkiye','turkey')
    for c in FLAGS:
        if re.search(r'\b'+c.lower()+r'\b', loc):
            return c
    for c, cities in bot.CITY_GROUPS.items():
        if any(re.search(r'\b'+city+r'\b', loc) for city in cities):
            return c


def description(job):
    if job['source'].startswith('TG @'):
        return job['snippet']
    if job['source'] == 'LinkedIn':
        return bot.linkedin_job_details(job['link'])
    try:
        response = bot.SESSION.get(job['link'], timeout=15)
        response.raise_for_status()
    except bot.requests.RequestException:
        return ''
    soup = bot.BeautifulSoup(response.text, 'html.parser')
    for script in soup.select('script[type="application/ld+json"]'):
        try:
            data = json.loads(script.string or '')
        except ValueError:
            continue
        items = data if isinstance(data, list) else [data]
        for item in items:
            if isinstance(item, dict) and item.get('@type') == 'JobPosting' and isinstance(item.get('description'), str):
                return bot.BeautifulSoup(item['description'], 'html.parser').get_text('\n', strip=True)
    node = soup.select_one('#jobDescriptionText, [itemprop="description"], .job-description, .job_description, [data-test="jobDescriptionContent"], [data-at="job-ad-description"], .jd')
    return node.get_text('\n', strip=True) if node else ''


PRIMARY = re.compile(r'\b(?:(?:network(?:ing)?|noc|data ?cent(?:er|re)|firewall|routing and switching|cisco aci)(?: (?:security|infrastructure|operations?|support|automation|systems?|services?|network|design|senior|solutions?)){0,3} (?:engineer|architect|specialist|administrator|admin|analyst|technician|consultant|lead)|network operations cent(?:er|re) (?:engineer|analyst|specialist|technician))\b', re.I)
SECONDARY = re.compile(r'\b(?:it (?:systems? )?admin(?:istrator)?|sysadmin|systems? administrator|(?:it )?infrastructure engineer|systems? engineer)\b', re.I)
BLOCK = re.compile(r'\b(?:intern(?:ship)?|junior|trainee|graduate|sales|presales|pre sales|recruiter|software|developer|help ?desk|service desk|marketing|social|manager|director|electrical|mechanical|facilities|cabling|entry level|student|werkstudent)\b', re.I)


def role(title):
    title = re.sub(r'[-/–&]+', ' ', title.lower())
    title = bot.clean(title)
    if BLOCK.search(title):
        return 0
    return 30 if PRIMARY.search(title) else 18 if SECONDARY.search(title) else 0


LOCAL = re.compile(r'\b(?:wir|und|für|oder|deine?|ihre|unser|suchen|aufgaben|bewerben|erfahrung|kenntnisse|anforderungen|netzwerk\w+|bewerbung|standort|deutschkenntnisse|verantwoordelijkheden|ervaring|wij|jouw|zoeken|vereisten|solliciteer|ons team|requisitos|experi[eê]ncia|empresa|buscamos|ofrecemos|responsabilidades|oferta de|conocimientos|trabajo|equipa|candidatura|wymagania|oferujemy|praca|obowiązki|doświadczenie|aranıyor|başvuru|için|veya|deneyim|talablar|vakansiya|tələblər)\b', re.I)


def english(title, body):
    if not role(title):
        return False
    text = re.sub(r'https?://\S+|\S+@\S+', ' ', title+'\n'+body)
    if len(re.findall(r'[a-zA-Z]+', body)) < 40 or LOCAL.search(text):
        return False
    if any(c.isalpha() and not c.isascii() for c in text):
        return False
    def confident(t):
        try:
            top = detect_langs(t)[0]
            return top.lang == 'en' and top.prob > .85
        except (LangDetectException, IndexError):
            return False
    if not confident(text):
        return False
    for line in re.split(r'[\n.!?;•]+', text):
        words = re.findall(r'[A-Za-z]+', line)
        prose = [w for w in words if not w.isupper() and len(w)>1]
        if len(prose) >= 5 and not confident(line):
            return False
    words = text.split()
    return all(confident(' '.join(words[i:i+70])) for i in range(0,len(words)-24,50))


# Specific technologies carry more weight than generic networking terms.
STRONG = 'ACI VXLAN EVPN Nexus APIC BGP OSPF EIGRP FortiGate Firepower Catalyst Spine-Leaf Palo-Alto IPSec SolarWinds'.split()
GENERAL = 'Cisco VLAN WAN LAN firewall routing switching GRE STP LLDP VDOM Python monitoring automation'.split()
OTHER = 'Juniper Junos Arista Checkpoint F5 MPLS SD-WAN Aruba Meraki AWS Azure GCP Kubernetes Terraform Ansible Linux VMware CCNP CCIE CCNA Windows'.split()
ALIASES = {'FortiGate':r'forti(?:gate|net|os)', 'Firepower':r'firepower|ftd', 'Palo-Alto':r'palo[ -]?alto', 'Spine-Leaf':r'spine[ -]leaf|leaf[ -]spine', 'STP':r'stp|spanning tree', 'VLAN':r'vlans?', 'firewall':r'firewalls?', 'Checkpoint':r'check ?point', 'SD-WAN':r'sd[ -]?wan'}
PATTERNS = {k:re.compile(r'\b(?:'+ALIASES.get(k,re.escape(k))+r')\b',re.I) for k in STRONG+GENERAL+OTHER}


def skills(text):
    return {k for k,p in PATTERNS.items() if p.search(text)}


def match(title, body, cv):
    points = role(title)
    required = skills(title+' '+body)
    shared = required & cv
    strong = shared.intersection(STRONG)
    core = shared.intersection(GENERAL[:12]) | strong
    if not points or len(core)<2 or (not strong and len(core)<4) or (points<30 and len(strong)<2):
        return 0, []
    years = re.findall(r'\b(\d{1,2})\+?\s+years? (?:of )?(?:relevant |professional |work )?experience',body,re.I)
    if any(int(n)>8 for n in years):
        return 0, []
    def weight(items):
        return sum(2 if k in STRONG else 1 for k in items)
    score = points + min(30, 8*len(strong)+4*len(core-strong)) + 40*weight(shared)/weight(required)
    return round(score), [k for k in PATTERNS if k in shared]
