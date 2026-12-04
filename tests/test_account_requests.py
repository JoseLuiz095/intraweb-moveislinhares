import io
import json
import unittest
from unittest.mock import patch

from test_social import DB, app


class AccountRequestTests(unittest.TestCase):
    endpoint = '/api/account-requests'
    credentials = {
        'name': 'Colaboradora Exemplo',
        'login': 'colab.exemplo',
        'email': 'colab@example.com',
        'password': 'minha senha exclusiva',
    }

    def setUp(self):
        self.db = DB()
        self.admin = {'id': 'ti', 'role': 'Administrador', 'active': True}
        self.db.records['groups'] = [
            {'id': 'loja', 'name': 'Loja', 'active': True},
            {'id': 'antigo', 'name': 'Antigo', 'active': False},
        ]
        for attribute, replacement in (
            ('conn', lambda: self.db),
            ('load', lambda c, kind: list(c.records.get(kind, []))),
            ('put', lambda c, kind, item: c.put(kind, item)),
        ):
            patcher = patch.object(app, attribute, replacement)
            patcher.start()
            self.addCleanup(patcher.stop)
        for memory in (app.ACCOUNT_REQUEST_ATTEMPTS, app.ATTEMPTS, app.SESSIONS):
            memory.clear()
            self.addCleanup(memory.clear)

    def request(self, path, body=None, user=None, csrf='token', origin='https://conecta.example.com'):
        handler = object.__new__(app.H)
        handler.path = path
        handler.client_address = ('127.0.0.1', 1)
        handler.headers = {'Origin': origin, 'Host': 'conecta.example.com', 'X-CSRF-Token': csrf}
        handler.session = lambda: (user, {'csrf': 'token'}) if user else None
        results = []
        handler.send = lambda status, data=None, cookie=None: results.append((status, data))
        if body is None:
            handler.do_GET()
        else:
            data = json.dumps(body).encode()
            handler.headers['Content-Length'] = str(len(data))
            handler.rfile = io.BytesIO(data)
            handler.do_POST()
        return results[0]

    def submit(self, **changes):
        return self.request(self.endpoint, {**self.credentials, **changes})

    def pending_request(self):
        self.assertEqual(self.submit()[0], 202)
        return self.db.records['account_requests'][0]

    def review(self, ident, decision, groups=None, **kwargs):
        return self.request(self.endpoint + '/review',
                            {'id': ident, 'decision': decision, 'groups': groups or []}, **kwargs)

    def test_pending_and_approval_with_original_password(self):
        item = self.pending_request()
        self.assertEqual(self.db.records['users'], [])
        self.assertNotIn(self.credentials['password'], str(item))
        self.assertEqual(self.request('/api/login', self.credentials)[0], 401)
        response = self.request(self.endpoint, user=self.admin)
        self.assertEqual(response[0], 200)
        self.assertEqual(response[1]['requests'][0]['login'], self.credentials['login'])
        self.assertNotIn('passwordHash', str(response))
        self.assertEqual(self.review(item['id'], 'approve', ['Loja'], user=self.admin)[0], 200)
        status, response = self.request('/api/login', self.credentials)
        self.assertEqual(status, 200)
        self.assertEqual(response['user']['role'], 'Colaborador')
        self.assertEqual(response['user']['groups'], ['Loja'])
        self.assertNotIn('passwordHash', response['user'])
        self.assertNotIn('passwordHash', self.db.records['account_requests'][0])
        self.assertEqual(self.review(item['id'], 'approve', user=self.admin)[0], 409)
        self.assertEqual(len(self.db.records['users']), 1)

    def test_review_permission_origin_csrf_and_active_group(self):
        item = self.pending_request()
        current = {'id': 'gestor', 'role': 'Colaborador', 'groups': ['TI'], 'adminPermissions': ['events']}
        self.assertEqual(self.request(self.endpoint)[0], 403)
        self.assertEqual(self.request(self.endpoint, user=current)[0], 403)
        self.assertEqual(self.review(item['id'], 'approve', user=current)[0], 403)
        self.assertEqual(self.review(item['id'], 'approve', user=self.admin, csrf='')[0], 403)
        self.assertEqual(self.request(self.endpoint, self.credentials, origin='https://outra.example.com')[0], 403)
        self.assertEqual(self.review(item['id'], 'approve', ['Antigo'], user=self.admin)[0], 400)
        self.assertFalse(self.db.records['users'])

    def test_rejection_duplicate_reuse_and_existing_account_conflict(self):
        item = self.pending_request()
        pending_conflict = self.submit(login='outro', email='COLAB@EXAMPLE.COM')
        self.assertEqual(pending_conflict[0], 409)
        self.assertEqual(self.submit(login='COLAB.EXEMPLO', email='outro@example.com'), pending_conflict)
        self.assertEqual(len(self.db.records['account_requests']), 1)
        self.assertEqual(self.review(item['id'], 'reject', user=self.admin)[0], 200)
        self.assertEqual(self.request('/api/login', self.credentials)[0], 401)
        self.assertNotIn('passwordHash', self.db.records['account_requests'][0])
        self.assertEqual(self.submit()[0], 202)
        new_item = self.db.records['account_requests'][-1]
        self.db.put('users', {'id': 'manual', 'email': 'COLAB@example.com', 'login': 'outro'})
        self.assertEqual(self.review(new_item['id'], 'approve', user=self.admin)[0], 409)
        self.assertEqual(self.submit(login='novo'), pending_conflict)

    def test_registration_validation_and_limits(self):
        self.assertEqual(self.submit(password='curta')[0], 400)
        self.assertEqual(self.submit(email='abc')[0], 400)
        self.assertEqual(self.submit(login='com espaço')[0], 400)
        self.assertEqual(self.submit(name='a'*5000)[0], 413)
        with patch.object(app, 'hashpw', return_value='hash'):
            for index in range(20):
                self.assertEqual(self.submit(login=f'colab{index}', email=f'colab{index}@example.com',
                                             role='Administrador', groups=['TI'])[0], 202)
        self.assertEqual(self.submit()[0], 429)
        item = self.db.records['account_requests'][0]
        self.assertNotIn('role', item)
        self.assertNotIn('groups', item)
