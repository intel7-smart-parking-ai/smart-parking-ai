import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import restore_assets as restore


class RestoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.dest = self.base / 'destination'
        self.archive = self.base / 'assets.zip'
        self.manifest = {'settings': {}, 'files': [{'source': 'model.bin',
            'destination': 'models/model.bin', 'group': 'core', 'bytes': 4,
            'sha256': restore.digest(b'good')}]}
        (self.base / 'RESTORE_MANIFEST.json').write_text(json.dumps(self.manifest))
        self.archive_with(b'good')

    def archive_with(self, data):
        with zipfile.ZipFile(self.archive, 'w') as z:
            z.writestr('model.bin', data)
            z.writestr('../escaped.env', 'must not be extracted')
            z.writestr('.env', 'must not be extracted')

    def run_restore(self, apply=True):
        with patch.object(restore, 'ROOT', self.base), contextlib.redirect_stdout(io.StringIO()):
            return restore.restore(self.archive, self.dest, apply=apply)

    def test_default_verifies_without_writing(self):
        self.run_restore(False)
        self.assertFalse(self.dest.exists())

    def test_allowlist_and_idempotent_restore(self):
        self.run_restore(); self.run_restore()
        self.assertEqual((self.dest/'models/model.bin').read_bytes(), b'good')
        self.assertFalse((self.dest/'.env').exists())
        self.assertFalse((self.base/'escaped.env').exists())

    def test_bad_hash_writes_nothing(self):
        self.archive_with(b'evil')
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            self.run_restore()
        self.assertFalse(self.dest.exists())

    def test_existing_file_is_preserved(self):
        (self.dest/'models').mkdir(parents=True)
        (self.dest/'models/model.bin').write_bytes(b'user')
        with self.assertRaisesRegex(ValueError, 'overwrite'):
            self.run_restore()
        self.assertEqual((self.dest/'models/model.bin').read_bytes(), b'user')
        self.assertFalse((self.dest/'assets.local.json').exists())

    def test_path_escape_rejected(self):
        for path in ('../secret', '/tmp/secret', 'C:/secret', 'models/../../secret', '..\\secret'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                restore.contained(self.dest, path)

    def test_download_integrity_and_size(self):
        self.manifest['distribution'] = {'url': 'https://example.invalid/assets.zip',
            'bytes': 4, 'sha256': restore.digest(b'good')}
        (self.base/'RESTORE_MANIFEST.json').write_text(json.dumps(self.manifest))
        for index, data in enumerate((b'good', b'evil', b'oversized', b'a')):
            with patch.object(restore, 'ROOT', self.base), patch.object(
                    restore.urllib.request, 'urlopen', return_value=io.BytesIO(data)):
                target = self.base / ('download-' + str(index))
                if data == b'good':
                    restore.download(target)
                    self.assertEqual(target.read_bytes(), data)
                else:
                    with self.assertRaises(ValueError):
                        restore.download(target)


if __name__ == '__main__':
    unittest.main()
