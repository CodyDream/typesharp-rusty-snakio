# Auto-commit setup

This repository is wired to automated snapshot jobs that commit and push
changes every 5 minutes.

## How it works

Three mechanisms keep this repo committed to GitHub:

1. **GitHub Actions workflow** (`.github/workflows/autocommit.yml`) — runs on
   GitHub every 5 minutes (`*/5 * * * *`). It commits any uncommitted changes
   present on GitHub and pushes to `main`. This is the persistent mechanism:
   it keeps running regardless of whether the local sandbox is alive.
   Scheduled runs can occasionally be delayed a few minutes during GitHub
   high-load periods. GitHub also auto-disables schedules after 60 days of
   no repository activity; this workflow's own commits count as activity.
2. **Local loop** — `/home/z/my-project/scripts/autocommit.sh` runs every
   300 seconds in the local sandbox while a session is alive, capturing work
   as it happens. Log: `/home/z/my-project/logs/autocommit.log`.
3. **Scheduled agent job** (id `556347`) — platform-level catch-up that runs
   the same script up to 3 times per day, covering periods when the local
   sandbox was recycled.

Each run stages all changes (`git add -A`, respecting `.gitignore`), commits
them with a timestamped `auto-commit:` message, and pushes to `origin/main`.
If nothing changed, the run is a no-op. If a push is rejected because the
remote moved ahead, the script rebases onto `origin/main` and pushes again.
A flock lock prevents overlapping local runs.

## Notes

- Commits are authored as `CodyDream <CodyDream@users.noreply.github.com>`.
- Locally, the push credential is stored in the repo-local git config
  (`.git/config`) on the machine where this job runs. On GitHub, the workflow
  uses the built-in `GITHUB_TOKEN` (repo default workflow permissions set to
  `write`).
- Rotate the personal access token from GitHub (Settings → Developer
  settings → Personal access tokens) if it is ever exposed, and update the
  stored remote URL and any secrets afterwards.
