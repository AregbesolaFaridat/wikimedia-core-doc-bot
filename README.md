# Wikimedia Core Documentation Bot

A conservative bot for proposing documentation-only formatting changes to Wikimedia's `mediawiki/core` repository through Gerrit.

## What it changes

The bot only processes Markdown files and makes two mechanical changes:

- removes trailing whitespace from each line;
- ensures each file ends with exactly one newline.

It skips `.git`, `vendor`, `node_modules`, and other generated/dependency directories. A run is capped at 20 files by default and supports dry-run mode.

The bot submits a Gerrit **change for review** using `refs/for/<branch>`. It does not create GitHub pull requests, merge changes, or push directly to a branch.

## Local usage

```bash
python3 bot.py --repo-dir /path/to/mediawiki-core --branch master --dry-run
python3 bot.py --repo-dir /path/to/mediawiki-core --branch master --max-files 20
```

For a real submission, configure Git identity and a Gerrit SSH remote, then run without `--dry-run`:

```bash
export GERRIT_SSH_URL='ssh://USERNAME@gerrit.wikimedia.org:29418/mediawiki/core.git'
python3 bot.py --repo-dir /path/to/mediawiki-core --branch master
```

The script creates a local commit and pushes it to Gerrit's review namespace. The resulting Gerrit change URL is printed by Git.

## GitHub Actions setup

The included workflow is manual-only by default. Before running it:

1. Create or use a Wikimedia developer account with Gerrit upload permission for the target project.
2. Add these repository secrets:
   - `GERRIT_USERNAME`: your Wikimedia developer username.
   - `GERRIT_SSH_PRIVATE_KEY`: an SSH private key authorized for that account.
3. Review the workflow inputs and keep `dry_run` enabled for the first run.
4. Trigger **Actions → Propose Wikimedia documentation formatting → Run workflow**.
5. Only disable dry-run after reviewing the list of files that would change.

The workflow defaults to the `master` branch because that is the conventional branch for `mediawiki/core`; change the input if the target project uses another branch.

## Safety defaults

- manual dispatch only;
- dry-run default is enabled;
- maximum 20 files per run;
- Markdown files only;
- no automatic merge;
- no GitHub pull request creation;
- no direct push to a protected branch.

This repository is a bot implementation and is not an official Wikimedia project.
