# Contributing

1. Fork the repository and create a topic branch from `main`.
2. Install the development environment: `pip install -e ".[dev]"`.
3. Start PostgreSQL with `docker compose up -d --wait postgres` and set the `DB_*` variables in `.env`.
4. Make your change with tests. Run `make lint` and `make test` before pushing.
5. Open a pull request describing what changed and why.

Commit messages follow the Conventional Commits style (`feat:`, `fix:`, `docs:`, `test:`, `chore:`).
