#!/bin/sh
# Creates a superuser.

. ./.venv/bin/activate
./.venv/bin/python ./manage.py createsuperuser --username luke --email luke@soiree.tech --skip-checks
