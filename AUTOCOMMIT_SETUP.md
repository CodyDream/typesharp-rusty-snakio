# Auto-commit setup

This repository is wired to an automated snapshot job that commits and pushes
changes every 5 minutes.

## How it works

- Script: `/home/z/my-project/scripts/autocommit.sh`
- Log: `/home/z/my-project/logs/autocommit.log`
- Schedule: every 300 seconds (5 minutes) via a scheduled agent job

Each run stages all changes (`git add -A`, respecting `.gitignore`), commits
them with a timestamped `auto-commit:` message, and pushes to `origin/main`.
If nothing changed, the run is a no-op. If the push is rejected because the
remote moved ahead, the script rebases onto `origin/main` and pushes again.

## Notes

- Commits are authored as `CodyDream <CodyDream@users.noreply.github.com>`.
- The push credential is stored in the repo-local git config (`.git/config`)
  on the machine where this job runs. Rotate the personal access token from
  GitHub (Settings → Developer settings → Personal access tokens) if it is
  ever exposed, and update the stored remote URL afterwards.
