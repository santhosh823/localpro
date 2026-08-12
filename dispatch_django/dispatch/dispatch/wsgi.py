"""WSGI config for the dispatch project."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dispatch.settings')

application = get_wsgi_application()
