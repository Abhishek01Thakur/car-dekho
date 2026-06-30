---
name: push-to-github
description: Commit local changes and push them to an existing GitHub repository using a Personal Access Token (PAT) read from the GITHUB_PAT environment variable. Use when asked to push changes, commit and push, sync to GitHub, or upload work to the remote repo. Windows/PowerShell.
---

# Push to GitHub (PAT auth)

Commits all local changes and pushes them to an **already-existing** GitHub repo.
Authentication uses a Personal Access Token supplied through the `GITHUB_PAT`
environment variable. The token is passed to git **only at push time** via an
in-memory HTTP `Authorization` header — it is never written to `.git/config`,
the remote URL, or any file.

The driver is **[.claude/skills/push-to-github/driver.ps1](.claude/skills/push-to-github/driver.ps1)**.

## Prerequisites

- **git** installed and on `PATH`.
- **`GITHUB_PAT`** set for the session. Set it before invoking:
  ```powershell
  $env:GITHUB_PAT = '<your-personal-access-token>'
  ```
  The token needs push access to the target repo:
  - Classic PAT: `repo` scope.
  - Fine-grained PAT: **Contents: Read and write** on the target repository.
- The **target repo already exists on GitHub**. This skill does not create it.

## Run (agent path)

First push from this folder (no remote configured yet) — pass the repo URL:

```powershell
& '.claude/skills/push-to-github/driver.ps1' `
    -RepoUrl 'https://github.com/<owner>/<repo>.git' `
    -Message 'Add CarCompass AI documentation'
```

Subsequent pushes (origin already set) — URL optional:

```powershell
& '.claude/skills/push-to-github/driver.ps1' -Message 'Update deployment guide'
```

Push to a non-default branch:

```powershell
& '.claude/skills/push-to-github/driver.ps1' -Branch 'develop' -Message 'WIP'
```

### Parameters

| Parameter   | Required            | Default                     | Notes |
|-------------|---------------------|-----------------------------|-------|
| `-RepoUrl`  | First run only      | reuses existing `origin`    | Clean HTTPS URL, e.g. `https://github.com/owner/repo.git`. Must NOT contain a token. |
| `-Message`  | No                  | `Update: <timestamp>`       | Commit message. |
| `-Branch`   | No                  | `main`                      | Branch to push to (created/initialized if new). |

## What it does

1. Verifies `git` is available and `GITHUB_PAT` is set.
2. Runs `git init -b <branch>` if the folder is not yet a repo.
3. Adds/updates the `origin` remote to `-RepoUrl` (stored **without** the token).
4. Sets a local commit identity if none is configured.
5. `git add -A` then commits (skips the commit if nothing changed).
6. Pushes with `git -c http.extraheader="AUTHORIZATION: basic <base64>" push -u origin <branch>`.

## Run it by hand

The manual equivalent of the push step (token never stored):

```powershell
$b64 = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("x-access-token:$env:GITHUB_PAT"))
git -c http.extraheader="AUTHORIZATION: basic $b64" push -u origin main
```

## Gotchas

- **Never commit the PAT.** It lives only in `$env:GITHUB_PAT`. Don't add it to a
  file, `.git/config`, or the remote URL. If you ever paste a token into a file,
  rotate it.
- The token briefly appears in the git **process arguments** during the push
  (via `-c http.extraheader`). Acceptable on a single-user machine; for stricter
  setups use Git Credential Manager instead.
- The Car-dekho folder is **not a git repo yet** — the first run will `git init`
  it. Add a `.gitignore` first if there are files you don't want pushed (e.g. any
  `.env`).
- This skill pushes; it does not pull/merge. If the remote has commits you don't
  have locally, the push will be rejected — resolve that manually.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `GITHUB_PAT environment variable is not set` | `$env:GITHUB_PAT = '<token>'` then re-run. |
| `No 'origin' remote configured` | Re-run with `-RepoUrl 'https://github.com/<owner>/<repo>.git'`. |
| Push fails with `403`/auth error | PAT lacks push scope, expired, or wrong repo — check `repo` / Contents: write, and the URL owner/name. |
| Push rejected (non-fast-forward) | Remote has newer commits; `git pull --rebase` (with the same header) then re-run. |
| `git is not installed` | Install Git for Windows and reopen the shell. |
