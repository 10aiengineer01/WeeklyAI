# AGENTS Instructions for WeeklyAI

## Project Goal
The aim of this repository is to build a website for the **WeeklyAI** newsletter. The newsletter covers the latest topics in the field of artificial intelligence. The web app should allow visitors to subscribe with their email address and read previous articles.

## Current State
- The project is a fresh Django 5.x project located in `weeklyai/`.
- It contains only the default settings, URLs, and management scripts created by `django-admin startproject`.
- No apps, models, or views have been created yet.

## Directory Overview
```
README.md            - Project name placeholder
weeklyai/
  manage.py          - Standard Django management script
  weeklyai/
    __init__.py
    asgi.py
    settings.py      - Default Django settings
    urls.py          - Only admin site routes
    wsgi.py
```

## Guidelines for Contributors
1. Use Django best practices when adding apps and models.
2. Add tests for any new functionality when possible.
3. Keep code style consistent with Django's defaults (PEP 8).
4. Update documentation and this file if project goals or structure change.
5. If adding dependencies, list them in `requirements.txt` and ensure they are open source.
6. When implementing newsletter signup and article models, keep data privacy in mind.

7. Use the `setup.sh` script to create a virtual environment, install dependencies from `requirements.txt`, and apply migrations before running tests.
