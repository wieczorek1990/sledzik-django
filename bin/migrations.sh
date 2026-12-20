#!/bin/sh
# Runner.

set -eu

cd "$(dirname "$0")/.."

. ./bin/envs.sh
./.venv/bin/python manage.py makemigrations --noinput
