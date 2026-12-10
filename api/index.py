import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(BASE_DIR, 'backend')
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'taskmanager.settings')

import django
from django.core.wsgi import get_wsgi_application

django.setup()

from django.db import connection
from tasks.models import Task

if 'tasks_task' not in connection.introspection.table_names():
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Task)

app = get_wsgi_application()
