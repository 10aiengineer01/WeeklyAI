# WeeklyAI

## Running the Project

1. Run `./setup.sh` to create the virtual environment, install dependencies and
   apply migrations.
2. Activate the environment with `source .venv/bin/activate`.
3. Start the development server using `python weeklyai/manage.py runserver`.

### Supabase

Create a `.env` file in the project root and define `SUPABASE_URL` and
`SUPABASE_KEY` inside it. These values will be loaded automatically so the
application can store newsletter registrations in Supabase.

Once running, visit `http://localhost:8000/impressum/` for the Impressum and
`http://localhost:8000/datenschutz/` for the Datenschutzerkl\u00e4rung. Both pages
set focus to the main content block on load.
