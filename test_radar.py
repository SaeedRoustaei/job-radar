import unittest
from unittest.mock import patch
import json
import tempfile
from pathlib import Path
from unittest.mock import Mock
import requests
import matching
import radar
from bot import load_resume
CV = matching.skills(load_resume())
BODY = ('We are looking for an experienced network engineer to join our team in Berlin. '
        'You will design and maintain Cisco ACI fabrics and support our existing Nexus switches. '
        'You should have hands-on experience with VXLAN and BGP and be able to resolve complex incidents.')
from bot import link_key, stable_link


def db():
    return {'sent': {}, 'pending': {}, 'offset': 0}


def job(title='IT Administrator'):
    return dict(title=title, source='test', snippet='', location='Germany', link='https://example.org/view?jk=1')


class Pipeline(unittest.TestCase):
    def test_query_identity(self):
        u = job()['link']
        self.assertNotEqual(link_key(u), link_key(u+'2'))
        self.assertEqual(link_key(u), link_key(u+'&utm_source=test'))
        self.assertEqual(stable_link(u+'&utm_source=test'), u+'&utm_source=test')

    def test_eligibility(self):
        for text, expected in [('No visa sponsorship available.', 'no'), ('Visa sponsorship available', 'yes'), ('Local candidates only', 'no'), ('No relocation allowance', 'unknown'), ('Work permit assistance', 'unknown'), ('No citizenship required', 'unknown'), ('No visa sponsorship. We offer visa sponsorship for senior hires.', 'unknown')]:
            with self.subTest(text=text):
                self.assertEqual(radar.eligibility(text)[0], expected)

    @patch('matching.description', return_value='')
    def test_roles_without_details(self, detail):
        for title in ['Network Engineer', 'Datacenter Network Engineer', 'IT Administrator', 'NOC Engineer']:
            d = db()
            radar.enqueue(d, job(title), CV)
            self.assertFalse(d['pending'])
        d = db()
        radar.enqueue(d, job('Accountant'), set())
        radar.enqueue(d, dict(job(), snippet='Local candidates only'), set())
        self.assertFalse(d['pending'])

    @patch('radar.time.sleep')
    @patch('radar.save')
    @patch('matching.description', return_value=BODY)
    @patch('radar.sources.send_message')
    def test_retry(self, send, detail, save, sleep):
        send.side_effect = [requests.HTTPError(response=Mock(status_code=429)), {'result': {'message_id': 1}}]
        d = db()
        radar.enqueue(d, job(), CV)
        radar.deliver(d)
        self.assertTrue(d['pending'])
        self.assertFalse(d['sent'])
        radar.deliver(d)
        radar.enqueue(d, job(), CV)
        self.assertIn('🇩🇪 Germany', send.call_args.args[0])
        self.assertIn('%', send.call_args.args[0])
        self.assertTrue(d['sent'])
        self.assertFalse(d['pending'])

    def test_language(self):
        self.assertTrue(matching.english('Network Engineer',BODY))
        for local in ['Wir suchen dich.', 'مهندس شبكات', 'Работа', 'Requisitos del puesto', 'Wij zoeken jou', 'O candidato deve ter conhecimentos de redes e protocolos de internet.']:
            self.assertFalse(matching.english('Network Engineer',BODY*15+'\n'+local))
        self.assertFalse(matching.english('Ingeniero de redes', BODY))

    def test_skill_and_role(self):
        for title in ['Network Engineer','Datacenter Network Engineer','NOC Engineer','IT Administrator']:
            self.assertGreaterEqual(matching.match(title,BODY,CV)[0],80)
        for title in ['Network Sales Engineer','Junior Network Engineer','Software Engineer','Social Network Engineer']:
            self.assertEqual(matching.match(title,BODY,CV)[0],0)
        self.assertEqual(matching.match('IT Administrator','Windows Linux Cisco office automation',CV)[0],0)
        self.assertEqual(matching.match('Network Engineer',BODY+' 12 years of experience',CV)[0],0)
        self.assertLess(matching.match('Network Engineer',BODY,{'BGP','Cisco'})[0],80)

    def test_legacy_files(self):
        with tempfile.TemporaryDirectory() as folder, patch('radar.DB',Path(folder)/'test.json'):
            radar.save(db())
            old = Path(folder)/'jobs.json'
            old.write_text('\n')
            (Path(folder)/'seen.json').write_text(json.dumps({job()['link']:'old'}))
            self.assertIn(link_key(job()['link']), radar.load()['sent'])
            old.write_text('{bad')
            with self.assertRaisesRegex(ValueError,'jobs.json'):
                radar.load()

    def test_history(self):
        with tempfile.TemporaryDirectory() as folder, patch('radar.DB',Path(folder)/'test.json'):
            url='https://de.linkedin.com/jobs/view/network-engineer-12345678?trk=a'
            radar.save(dict(db(),sent={url:{'at':'2019','status':'sent'}},pending={'old':{}}))
            d = radar.load()
            self.assertIn('https://www.linkedin.com/jobs/view/12345678',d['sent'])
            self.assertFalse(d['pending'])
            self.assertEqual(link_key('https://at.indeed.com/viewjob?jk=123&from=search'),link_key('https://indeed.com/jobs?vjk=123'))
            self.assertEqual(link_key('https://t.me/s/JobA/1'),link_key('https://t.me/joba/1?single'))

    @patch('radar.time.sleep')
    @patch('radar.save')
    @patch('radar.sources.send_message',side_effect=TimeoutError())
    @patch('matching.description',return_value=BODY)
    def test_repost_and_ambiguous_send(self,detail,send,save,sleep):
        d=db()
        for url in ['https://a.org/1','https://b.org/2']:
            radar.enqueue(d,dict(job(),link=url),CV)
        radar.deliver(d)
        radar.deliver(d)
        self.assertEqual(send.call_count,1)
        self.assertEqual(next(iter(d['sent'].values()))['status'],'unconfirmed')

    def test_flags(self):
        self.assertEqual(len(matching.FLAGS),12)
        self.assertEqual(matching.country('Erbil'),'Iraq')
        self.assertEqual(matching.country('Frankfurt, Germany'),'Germany')
        self.assertEqual(matching.country('Vienna'),'Austria')

    @patch('radar.save')
    @patch('radar.sources.CHAT_ID', '123')
    @patch('radar.sources.tg_api')
    def test_manual_applied(self, api, save):
        d = db()
        url = job()['link']
        d['sent'][url] = {'id':'abc','link':url,'status':'sent'}
        api.return_value = {'result':[{'update_id':44,'callback_query':{'data':'applied:abc','message':{'message_id':3,'chat':{'id':123,'type':'private'}}}}]}
        radar.callbacks(d)
        self.assertEqual(d['sent'][url]['status'], 'applied')
        self.assertEqual(d['offset'],45)
