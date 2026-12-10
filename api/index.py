import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'taskmanager.settings')

import django
from django.core.wsgi import get_wsgi_application
from django.core.management import call_command

django.setup()
call_command('migrate', interactive=False, verbosity=0)

app = get_wsgi_application()
