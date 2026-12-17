*[Version française](README.fr.md)*

# Memento

A personal "memento mori" web app: your life drawn as a grid of weeks, lived and
remaining, up to a deadline you choose. One row per year of life, 52 boxes per row.

- **Grid**: weeks lived, the current week, weeks remaining.
- **Timeline**: life periods colour stretches of weeks, milestones mark a date.
- **Journal**: a note and a mood per week, an in-app reminder for the current week and
  a streak of written weeks.
- **Goals**: placed on a date, with the weeks left and what was achieved or dropped.
- **Figures**: days, weeks, weekends, summers and birthdays left, and custom counters
  ("see my parents, 6 times a year").
- **Quote of the day** from Marcus Aurelius, Seneca and Epictetus, in public-domain
  translations with their reference.
- **Poster**: the grid as an A3 or A4 SVG, printable to PDF from the browser.
- **Deadline**: a target age, an exact date, or a suggestion from the INSEE life
  expectancy table for your age and sex.
- **Single user, local**: one password, your data stays in a PostgreSQL volume on your
  machine.
- **Bilingual** interface (French and English), light and dark themes.

The scope and the domain rules are in [SPEC.md](SPEC.md) (in French).

## Run it

Requirements: Docker with Compose, and [uv](https://docs.astral.sh/uv/) for the setup
script.

```sh
make setup   # asks for your access password, writes .env (only the hash is stored)
make up      # builds and starts the app
```

Then open <http://127.0.0.1:8090>. The app listens on the loopback interface only; set
`MEMENTO_BIND=0.0.0.0` in `.env` to reach it from your home network.

## Develop

```sh
make check      # lint, tests (backend against a throwaway PostgreSQL), frontend build
make dev-api    # API with reload on :8010, password "dev"
make dev-web    # Vite dev server, proxying /api to :8010
```

| Part | Stack |
|---|---|
| `backend/` | Python, FastAPI, SQLAlchemy, Alembic, PostgreSQL, managed with uv |
| `frontend/` | SvelteKit (static single-page app), TypeScript, Vitest |

## Data source

The deadline suggestion uses *Insee, Espérances de vie, bilan démographique 2022*
(<https://www.insee.fr/fr/statistiques/6686513>): the mean number of years left to live
at each age, by sex, for France in 2022. It is a period life expectancy, not an
individual forecast. The raw file is versioned with its SHA-256 checksum and the
packaged table is rebuilt from it in CI.

The quotes come from Wikisource and were checked against the source pages: Marcus
Aurelius translated by Jules Barthélemy-Saint-Hilaire (1876) and George Long (1862),
Seneca by Joseph Baillard (1861, Hachette edition of 1914), Epictetus by Jean-Marie
Guyau (1875) and George Long (1877).
