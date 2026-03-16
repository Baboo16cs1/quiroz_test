import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV_PATH = os.path.join(BASE_DIR, '.venv')
VENV_PATH_PACKAGES = os.path.join(VENV_PATH, 'lib/python3.12/site-packages')
sys.path.insert(0, VENV_PATH_PACKAGES)

from decouple import config
from django.core.wsgi import get_wsgi_application

PROJECT_NAME = config('PROJECT_NAME')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'coreapp.settings')
application = get_wsgi_application()