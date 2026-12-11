"""Job Radar 10: separate collection, eligibility, delivery and manual actions."""
import html
import json
import re
import time
from datetime import datetime, timezone, timedelta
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
    if DB.exists():
        return json.loads(DB.read_text(encoding='utf8'))
    # Import only actually delivered legacy cards, NOT the old rejected/seen list.
    old = sources.load_json('jobs.json', {})
    return {'sent': {sources.link_key(j['link']): {'at': now(), 'status': 'sent'} for j in old.values() if j.get('msg_id') and j.get('link')}, 'pending': {}, 'offset': sources.load_json('state.json', {}).get('offset', 0)}


def now():
    return datetime.now(timezone.utc).isoformat()


def save(db):
    tmp = DB.with_suffix('.tmp')
    tmp.write_text(json.dumps(db, ensure_ascii=False), encoding='utf8')
    tmp.replace(DB)


def enqueue(db, job, skills):
    url = job['link']
    if urlsplit(url).scheme not in {'http', 'https'} or not urlsplit(url).hostname:
        return
    key = sources.link_key(url)
    if key in db['sent'] or key in db['pending']:
        return
    title, body = job['title'], job.get('snippet', '')
    if not ROLE.search(f'{title} {body}' if job['source'].startswith('TG @') else title):
        return
    if job['source'] == 'LinkedIn' and not body:
        body = sources.linkedin_job_details(url)
        time.sleep(2)
    visa, evidence = eligibility(title + '. ' + body)
    if visa == 'no':
        return
    matched = sorted(s for s in skills if re.search(r'(?<!\w)' + re.escape(s) + r'(?!\w)', title + ' ' + body, re.I))
    db['pending'][key] = dict(job, snippet=body[:350], visa=visa, evidence=evidence, skills=matched[:10])


def deliver(db):
    for key, job in list(db['pending'].items()):
        jid = sources.job_id(key)
        visa = 'اسپانسر ذکر شده' if job['visa'] == 'yes' else 'نامشخص؛ بررسی کن'
        lines = [job['title'], ' | '.join(filter(None, [job.get('company'), job.get('location'), job['source']])), 'ویزا: ' + visa, job['evidence'], 'مهارت‌های مشترک: ' + (', '.join(job['skills']) or 'از متن موجود مشخص نیست'), job['snippet'] or 'شرح در دسترس نیست؛ اصل آگهی را ببین.']
        keys = [[{'text': 'مشاهده آگهی / اپلای دستی', 'url': job['link']}], [{'text': 'اپلای کردم', 'callback_data': 'applied:'+jid}, {'text': 'رد کردم', 'callback_data': 'skip:'+jid}]]
        if PDF.is_file():
            keys.append([{'text': 'دریافت PDF رزومه', 'callback_data': 'pdf:'+jid}])
        try:
            sources.send_message('\n'.join(html.escape(line) for line in lines if line), {'inline_keyboard': keys})
        except Exception as exc:
            print('[!] Delivery deferred:', type(exc).__name__)
            continue
        db['sent'][key] = {'id': jid, 'at': now(), 'status': 'sent', 'title': job['title'], 'link': job['link']}
        del db['pending'][key]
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
    deliver(db)
    skills = sources.resume_skills(sources.load_resume())
    cutoff = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
    db['sent'] = {k:r for k,r in db['sent'].items() if r['at'] >= cutoff or r['status'] in {'applied','skip'}}
    for job in sources.collect_all():
        enqueue(db, job, skills)
    save(db)
    print(f"Queued for delivery: {len(db['pending'])}")
    deliver(db)


if __name__ == '__main__':
    run()
