## Setup / Install

1. Clone the repository:

   ```bash
   git clone https://github.com/branditrujillo2130/Activity-journal.git
   ```

2. Enter the project folder:

   ```bash
   cd Activity-journal
   ```

3. Create a virtual environment:

   ```bash
   python3 -m venv .venv
   ```

4. Activate the virtual environment:

   ```bash
   source .venv/bin/activate
   ```

5. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```# This is how I did it last lesson


## Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

Open the .env file and update the following values:

- FLASK_ENV: Specifies the application environment.
- JWT_SECRET: A private secret used for JWT authentication.
- DATABASE_URL: The database connection URL. If left unset
  in development, the application uses SQLite (dev.db).

The actual .env file is ignored by Git to prevent sensitive
information from being shared. The .env.example file is
tracked and provides a template without real secrets.

## Database / Migrations

The development environment uses SQLite by default,
with the database stored in instance/dev.db.

For the initial migration setup:

```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

If the migrations folder already exists, skip the
initialization:

```bash
flask db upgrade
```

When changes are made to the database models:

```bash
flask db migrate -m "Update models"
flask db upgrade
```