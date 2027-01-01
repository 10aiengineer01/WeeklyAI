# WeeklyAI

Newsletter-Plattform mit Archiv, Anmeldung und Abmeldung (Django, Supabase, Vercel).
**Live:** https://weeklyai.vercel.app

## Running the Project

1. Run `./setup.sh` to create the virtual environment, install dependencies and
   apply migrations.
2. Activate the environment with `source .venv/bin/activate`.
3. Start the development server using `python weeklyai/manage.py runserver`.
4. Visit `/newsletter/` to browse archived newsletter issues fetched from Supabase.

### Supabase

Create a `.env` file in the project root and define `SUPABASE_URL` and one of
`SUPABASE_SERVICE_KEY` or `SUPABASE_SERVICE_ROLE_KEY`. These service keys bypass
the row level security policies that protect the newsletter table. If you only
provide the public `SUPABASE_KEY`, inserting new signups may fail with a row
level security error.

Once running, visit `http://localhost:8000/impressum/` for the Impressum and
`http://localhost:8000/datenschutz/` for the Datenschutzerkl\u00e4rung. Both pages
set focus to the main content block on load.
