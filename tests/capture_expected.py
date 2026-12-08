"""원본(.venv)이 실제로 내는 결과를 tests/expected/features.json에 쓴다. 한 번만 돌린다.

    .\.venv\Scripts\python.exe tests\capture_expected.py
"""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bakerydemo.settings.dev')

import django  # noqa: E402

django.setup()

import json  # noqa: E402

from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402
from django.test.utils import override_settings  # noqa: E402

from tests import features  # noqa: E402

if os.path.exists(features.EXPECTED) and '--force' not in sys.argv:
    sys.exit('기대값이 이미 있다: %s (고치지 않는다)' % features.EXPECTED)

runner = DiscoverRunner(verbosity=0, interactive=False)
runner.setup_test_environment()
old = runner.setup_databases()
media = tempfile.mkdtemp()
try:
    with override_settings(MEDIA_ROOT=media):
        features.load_site()
        client = Client()
        data = {name: features.norm(fn(client)) for name, fn in features.COLLECTORS.items()}
finally:
    runner.teardown_databases(old)
    runner.teardown_test_environment()
    shutil.rmtree(media, ignore_errors=True)

with open(features.EXPECTED, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
print('wrote', features.EXPECTED)
