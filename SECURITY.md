# Security Policy

Please report vulnerabilities privately through GitHub's "Report a vulnerability" option on the repository's Security tab rather than opening a public issue.

Credentials are read from environment variables or an untracked `.env` file. Never commit real credentials; `.env` is git-ignored and `.env.example` contains placeholders only.
