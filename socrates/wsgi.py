"""
WSGI config for socrates project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'socrates.settings')

application = get_wsgi_application()
