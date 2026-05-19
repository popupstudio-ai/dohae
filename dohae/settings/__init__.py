import os

from .base import *

if os.environ.get('DOHAE_PRODUCTION') == 'True':
    from .production import *
    print('Production settings loaded')
else:
    from .local import *
    print('Local settings loaded')
