"""Job Radar 11: strict screening and persistent delivery reservations."""
import hashlib
import os
import subprocess
import matching
import html
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import bot as sources

DB = Path('radar-state.json')
PDF = Path('resume.pdf')
ROLE = re.compile(r'\b(?:network(?:ing)?|noc|datacent(?:er|re)|data cent(?:er|re)|it admin(?:istrator)?|sysadmin|systems? (?:administrator|engineer)|infrastructure engineer|cisco|bgp|routing|switching|firewall)\b', re.I)
NEG = re.compile(r'\b(?:no (?:work )?visa sponsorship|(?:visa )?sponsorship (?:will not be|is not) (?:provided|offered|available)|(?:iranian (?:applicants|nationals|citizens) (?:are )?not (?:eligible|accepted)|(?:applicants|candidates) from iran (?:are )?not eligible)|(?:local|domestic) (?:hires|applicants|candidates) only|no sponsorship (?:is )?(?:available|provided)|(?:visa )?sponsorship (?:is )?(?:not available|not provided|unavailable)|(?:cannot|can\x27t|unable to|do not|will not) (?:provide |offer )?(?:visa sponsorship|sponsor (?:a |work |employment )?visas?|sponsor (?:applicants|candidates))|(?:local (?:candidates|applicants|residents)|(?:citizens|nationals|residents) of [\w -]{2,35}) only|only (?:local (?:candidates|applicants)|open to (?:local residents|citizens|nationals))|must (?:already |currently )?(?:be (?:legally )?(?:authori[sz]ed|eligible) to work|have (?:a )?(?:valid |existing )?work permit)|(?:citizenship|nationality) (?:is )?required)\b', re.I)
POS = re.compile(r'\b(?:visa sponsorship (?:is )?(?:available|provided|offered)|(?:we (?:can |will )?sponsor (?:work )?visas?|we (?:provide|offer) visa sponsorship))\b', re.I)


def eligibility(text):
    # A conflict is for the applicant to review, not a reason to suppress the ad.
    negatives, positives = [], []
    for clause in re.split(r'[.!?;\n]', text):
        n = next((m for m in NEG.finditer(clause) if not re.search(r'\b(?:no|not|without)\s*$', clause[:m.start()], re.I) and not re.match(r'\s+(?:(?:is|will be)\s+)?(?:required|needed)\b', clause[m.end():], re.I)), None)
        if n:
            negatives.append(n.group())
        # Do not count the positive substring inside 'no visa sponsorship available'.
        for p in POS.finditer(clause):
            if (not n or p.start() >= n.end()) and not re.search(r'\b(?:not|no|never)\s*$', clause[:p.start()], re.I):
                positives.append(p.group())
    if negatives and positives:
        return 'unknown', ' / '.join([negatives[0], positives[0]])
    if negatives:
        return 'no', negatives[0]
    return ('yes', positives[0]) if positives else ('unknown', '')


def load():
    db = json.loads(DB.read_text(encoding='utf8')) if DB.exists() else {'sent': {}, 'pending': {}, 'offset': sources.load_json('state.json', {}).get('offset', 0)}
    if db.get('version') != 11:
        # Legacy queues only held snippets. Rebuild from original sources instead.
        db['pending'] = {}
        db['version'] = 11
    for key, record in list(db['sent'].items()):
        canonical = sources.link_key(record.get('link') or key)
        if key != canonical:
            db['sent'].setdefault(canonical, db['sent'].pop(key))
    for name in ('jobs.json', 'seen.json'):
        path = DB.parent / name
        if not path.exists():
            continue
        raw = path.read_text(encoding='utf-8-sig').strip()
        if not raw:
            print(f'[!] Empty legacy file skipped: {name}')
            continue
        try:
            old = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f'Invalid history in {name}; restore a valid copy before sending') from exc
        links = old if name == 'seen.json' else (r.get('link') for r in old.values())
        for link in links:
            if isinstance(link,str) and link.startswith(('http://','https://')):
                db['sent'].setdefault(sources.link_key(link), {'at':now(), 'status':'legacy'})
    return db


def now():
    return datetime.now(timezone.utc).isoformat()


def save(db):
    tmp = DB.with_suffix('.tmp')
    tmp.write_text(json.dumps(db, ensure_ascii=False), encoding='utf8')
    tmp.replace(DB)


def digest(text):
    return hashlib.sha256(' '.join(re.findall(r'\w+', text.casefold())).encode()).hexdigest()


def duplicate(db, job):
    return any((job.get('fingerprint') and r.get('fingerprint') == job['fingerprint']) or
               (job.get('position') and r.get('position') == job['position'])
               for r in db['sent'].values())


def enqueue(db, job, skills):
    url = job['link']
    if urlsplit(url).scheme not in {'http', 'https'} or not urlsplit(url).hostname:
        return
    key = sources.link_key(url)
    if key in db['sent'] or key in db['pending']:
        return
    title = job['title']
    country = matching.country(job.get('location',''))
    if not country or not matching.role(title):
        return
    body = matching.description(job)
    if job['source'] == 'LinkedIn':
        time.sleep(2)
    if not body or not matching.english(title, body):
        return
    score, matched = matching.match(title, body, skills)
    if score < 80:
        return
    visa, evidence = eligibility(title + '. ' + body)
    if visa == 'no':
        return
    company = job.get('company') or ''
    position = digest(f'{title} {company} {country}') if company else None
    body_key = digest(re.sub(r'https?://\S+', '', body))
    card = dict(job, country=country, snippet=sources.clean(body)[:350], visa=visa, evidence=evidence,
                skills=matched[:10], score=score, position=position, fingerprint=body_key)
    if not duplicate(db, card):
        db['pending'][key] = card


def deliver(db):
    batch = []
    for key, job in sorted(db['pending'].items(), key=lambda pair: -pair[1]['score']):
        del db['pending'][key]
        if key in db['sent'] or duplicate(db, job):
            continue
        jid = sources.job_id(key)
        db['sent'][key] = dict(id=jid, at=now(), status='unconfirmed', title=job['title'], link=job['link'], position=job['position'], fingerprint=job['fingerprint'])
        batch.append((key, job, jid))
    save(db)
    if batch and os.getenv('RADAR_CHECKPOINT') == '1':
        subprocess.run(['bash', 'persist.sh'], check=True)
    for key, job, jid in batch:
        visa = 'اسپانسر ذکر شده' if job['visa'] == 'yes' else 'نامشخص؛ بررسی کن'
        country = job['country']
        loc = job.get('location','')
        lines = [matching.FLAGS[country] + ' ' + country, job['title'], f"🎯 تطابق تخمینی رزومه: {job['score']}%", ' | '.join(filter(None, [job.get('company'), loc if loc != country else '', job['source']])), 'ویزا: ' + visa, job['evidence'], 'مهارت‌های مشترک: ' + ', '.join(job['skills']), job['snippet']]
        keys = [[{'text': 'مشاهده آگهی / اپلای دستی', 'url': job['link']}], [{'text': 'اپلای کردم', 'callback_data': 'applied:'+jid}, {'text': 'رد کردم', 'callback_data': 'skip:'+jid}]]
        if PDF.is_file():
            keys.append([{'text': 'دریافت PDF رزومه', 'callback_data': 'pdf:'+jid}])
        try:
            reply = sources.send_message('\n'.join(html.escape(line) for line in lines if line), {'inline_keyboard': keys})
            db['sent'][key].update(msg_id=reply['result']['message_id'], status='sent')
        except Exception as exc:
            code = getattr(getattr(exc, 'response', None), 'status_code', 0)
            if 400 <= code < 500 and code != 408:
                del db['sent'][key]
                db['pending'][key] = job
                print('[!] Telegram rejected; deferred:', code)
            else:
                print('[!] Unconfirmed, automatic retry disabled:', jid, type(exc).__name__)
        save(db)
        time.sleep(1.1)


def callbacks(db):
    updates = sources.tg_api('getUpdates', {'offset': db['offset'], 'timeout': 0, 'allowed_updates': ['callback_query']})['result']
    for upd in updates:
        q = upd.get('callback_query', {})
        msg = q.get('message', {})
        if str(msg.get('chat', {}).get('id')) == sources.CHAT_ID and msg.get('chat', {}).get('type') == 'private':
            action, _, jid = q.get('data', '').partition(':')
            record = next((r for r in db['sent'].values() if r.get('id') == jid), None)
            if record and action in {'applied', 'skip'}:
                record.update(status=action, updated=now())
                save(db)
                try:
                    sources.tg_api('editMessageReplyMarkup', {'chat_id': sources.CHAT_ID, 'message_id': msg['message_id'], 'reply_markup': {'inline_keyboard': [[{'text': ('اپلای شد' if action == 'applied' else 'رد شد') + ' · مشاهده آگهی', 'url': record['link']}]]}})
                except Exception as exc:
                    print('[!] Status saved; card not updated:', type(exc).__name__)
            elif record and action == 'pdf' and PDF.is_file():
                sources.send_document('resume.pdf', PDF.read_bytes(), 'نسخه‌ی رزومه برای بررسی و ارسال دستی')
        db['offset'] = upd['update_id'] + 1
        save(db)


def run():
    if not sources.BOT_TOKEN or not sources.CHAT_ID:
        raise SystemExit('Set BOT_TOKEN and CHAT_ID')
    db = load()
    try:
        callbacks(db)
    except Exception as exc:
        print('[!] Callback retry needed:', type(exc).__name__)
    if sources.CALLBACK_ONLY:
        return
    skills = matching.skills(sources.load_resume())
    if not skills:
        raise SystemExit('Missing resume.txt or recognizable resume skills')
    for job in sources.collect_all():
        enqueue(db, job, skills)
    save(db)
    print(f"Queued for delivery: {len(db['pending'])}")
    deliver(db)


if __name__ == '__main__':
    run()
