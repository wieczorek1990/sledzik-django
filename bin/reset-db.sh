#!/bin/sh
# Resets the database.

. ./.venv/bin/activate
./.venv/bin/python ./manage.py reset_db --noinput
