import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app import app


class UploadTests(unittest.TestCase):
    def test_same_name_in_same_second_preserves_both_files(self):
        client = app.test_client()
        with TemporaryDirectory() as folder, patch.dict(app.config, UPLOAD_FOLDER=folder), \
                patch('app.datetime') as clock:
            clock.now.return_value.strftime.return_value = '20261227_120000'
            saved = []
            for payload in (b'first', b'second'):
                response = client.post('/api/upload', data={
                    'file': (io.BytesIO(payload), 'report.txt')
                })
                self.assertEqual(response.status_code, 201)
                path = Path(folder) / response.json['filename']
                self.assertEqual(path.suffix, '.txt')
                self.assertEqual(response.json['size'], len(payload))
                saved.append(path)

            # Check after both requests so an overwrite cannot pass unnoticed.
            self.assertEqual([p.read_bytes() for p in saved], [b'first', b'second'])
