# AGENTS Instructions for WeeklyAI

## Project Goal
The aim of this repository is to build a website for the **WeeklyAI** newsletter. The newsletter covers the latest topics in the field of artificial intelligence. The web app should allow visitors to subscribe with their email address and read previous articles.

## Current State
- The repository contains a Django 5.x project located in `weeklyai/`.
- The `newsletter` app stores sign-ups in a Supabase table and handles the full
  signup, verification and unsubscribe flow.
- Templates for the landing page, newsletter archive and legal pages are available.

## Directory Overview
```
README.md
weeklyai/
├── manage.py
├── newsletter/       # Django app with views, templates and tests
│   ├── emails.py
│   ├── supabase_client.py
│   └── templates/
└── weeklyai/
    ├── __init__.py
    ├── asgi.py
    ├── settings.py   # Django settings incl. Mailgun config
    ├── urls.py       # Routes for the newsletter app and admin
    └── wsgi.py
```

## Guidelines for Contributors
1. Use Django best practices when adding apps and models.
2. Add tests for any new functionality when possible.
3. Keep code style consistent with Django's defaults (PEP 8).
4. Update documentation and this file if project goals or structure change.
5. If adding dependencies, list them in `requirements.txt` and ensure they are open source.
6. When implementing newsletter signup and article models, keep data privacy in mind.
7. DO NEVER EXECUTE THE `setup.sh` FILE, YOUR ENVIRONMENT HAS NO ONLINE CONNECTION SO IT WON'T WORK!

Supabase credentials must be provided through `SUPABASE_URL` and one of
`SUPABASE_SERVICE_KEY`, `SUPABASE_SERVICE_ROLE_KEY` or `SUPABASE_KEY`.
Mailgun integration reads `MAILGUN_API_KEY`, `MAILGUN_DOMAIN` and `EMAIL_FROM`.
