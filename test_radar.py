import unittest
from unittest.mock import patch
import radar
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

    def test_roles_without_details(self):
        for title in ['Network Engineer', 'Datacenter Network Engineer', 'IT Administrator', 'NOC Engineer']:
            d = db()
            radar.enqueue(d, job(title), set())
            radar.enqueue(d, job(title), set())
            self.assertEqual(len(d['pending']), 1)
        d = db()
        radar.enqueue(d, job('Accountant'), set())
        radar.enqueue(d, dict(job(), snippet='Local candidates only'), set())
        self.assertFalse(d['pending'])

    @patch('radar.time.sleep')
    @patch('radar.save')
    @patch('radar.sources.send_message', side_effect=[RuntimeError(), {'result': {'message_id': 1}}])
    def test_retry(self, send, save, sleep):
        d = db()
        radar.enqueue(d, job(), set())
        radar.deliver(d)
        self.assertTrue(d['pending'])
        self.assertFalse(d['sent'])
        radar.deliver(d)
        radar.enqueue(d, job(), set())
        self.assertTrue(d['sent'])
        self.assertFalse(d['pending'])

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
