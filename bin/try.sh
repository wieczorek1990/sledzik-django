#!/bin/sh
# Trying...

set -euo pipefail

. ./.venv/bin/activate
. ./bin/envs.sh
./.venv/bin/python ./manage.py collectstatic --noinput
./.venv/bin/python ./manage.py makemigrations
./.venv/bin/python ./manage.py migrate
./.venv/bin/python ./manage.py runserver_plus 0.0.0.0:${PORT}\
 --cert-file ./certificates/cert.crt --key-file ./certificates/cert.key
