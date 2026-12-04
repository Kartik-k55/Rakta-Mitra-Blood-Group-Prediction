import os
import sys

# Ensure project root is on sys.path so app.py and sibling modules resolve cleanly
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# On Vercel Serverless (/var/task), the deployment directory and $HOME may be read-only.
# Redirect mutable runtime and library cache paths to /tmp before importing app.py
# so SQLite, Keras, Matplotlib, feedback_store, and secure_vault never hit PermissionError.
if os.environ.get('VERCEL') or not os.access(ROOT_DIR, os.W_OK):
    for tmp_sub in ('/tmp/.keras', '/tmp/.matplotlib', '/tmp/feedback_store', '/tmp/secure_vault'):
        os.makedirs(tmp_sub, exist_ok=True)
    os.environ.setdefault('KERAS_HOME', '/tmp/.keras')
    os.environ.setdefault('MPLCONFIGDIR', '/tmp/.matplotlib')

    import database
    database.DB_PATH = '/tmp/blood_group_app.db'

    import feedback
    feedback.FEEDBACK_DIR = '/tmp/feedback_store'
    feedback.IMAGES_DIR = os.path.join(feedback.FEEDBACK_DIR, 'images')
    feedback.MODELS_DIR = os.path.join(feedback.FEEDBACK_DIR, 'models')
    feedback.CORRECTIONS_FILE = os.path.join(feedback.FEEDBACK_DIR, 'corrections.json')
    feedback.VERSIONS_FILE = os.path.join(feedback.FEEDBACK_DIR, 'versions.json')

import app as main_app_module

if os.environ.get('VERCEL') or not os.access(ROOT_DIR, os.W_OK):
    main_app_module.SECURE_VAULT_DIR = '/tmp/secure_vault'

app = main_app_module.app
