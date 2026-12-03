# Wikimedia Core Documentation Bot

A conservative automation tool that proposes mechanical Markdown documentation cleanups to Wikimedia’s `mediawiki/core` project through Gerrit.

> This is an independent community tool. It is not an official Wikimedia Foundation project.

## Overview

Wikimedia’s primary code-review workflow is Gerrit. This bot clones `mediawiki/core`, identifies safe Markdown-only formatting issues, and submits a proposed Gerrit change for human review. It does not open GitHub pull requests because Wikimedia’s GitHub repositories are commonly mirrors, and pull requests against mirrored repositories may be closed automatically.

The bot is intentionally narrow in scope. It changes only:

- trailing whitespace at the end of Markdown lines;
- missing or repeated final newlines in Markdown files.

It skips dependency, build, generated, and VCS directories, including `.git`, `vendor`, `node_modules`, `dist`, `build`, and `coverage`.

## Safety model

The default operating mode is designed for review-first automation:

- manual GitHub Actions dispatch only;
- dry-run enabled by default;
- Markdown files only;
- maximum of 20 files per run by default;
- changes are submitted to Gerrit’s review namespace, not directly to a branch;
- no automatic merge;
- no GitHub pull-request creation;
- no credentials stored in the repository.

## Repository layout

```text
.
├── bot.py                         # Formatting and Gerrit submission logic
├── .github/workflows/propose.yml  # Manual GitHub Actions workflow
├── LICENSE                        # MIT license
└── README.md                      # Project documentation
```

## Quick start

### Local dry run

Clone Wikimedia Core and run the formatter without changing files:

```bash
git clone --depth 1 --branch master \
  https://gerrit.wikimedia.org/r/mediawiki/core.git mediawiki-core

python3 bot.py \
  --repo-dir ./mediawiki-core \
  --branch master \
  --max-files 20 \
  --dry-run
```

### Local Gerrit submission

A real submission requires a Wikimedia developer account with upload permission for the target project and an SSH key authorized for that account:

```bash
export GERRIT_SSH_URL="ssh://USERNAME@gerrit.wikimedia.org:29418/mediawiki/core.git"

python3 bot.py \
  --repo-dir ./mediawiki-core \
  --branch master \
  --max-files 20
```

The script creates a local commit and pushes it to `refs/for/master`, which creates a Gerrit change for review. It does not push directly to `master`.

## GitHub Actions setup

The included workflow is manual-only. To enable real Gerrit submissions:

1. Create or use a [Wikimedia developer account](https://www.mediawiki.org/wiki/Developer_account).
2. Create an SSH key for the account and add the public key to Gerrit.
3. Open this repository’s **Settings → Secrets and variables → Actions**.
4. Add the following repository secrets:

   - `GERRIT_USERNAME`: your Wikimedia developer username;
   - `GERRIT_SSH_PRIVATE_KEY`: the corresponding private SSH key.

5. Open **Actions → Propose Wikimedia documentation formatting → Run workflow**.
6. Keep `dry_run` set to `true` for the first run.
7. Review the candidate files in the workflow log.
8. Run again with `dry_run` set to `false` only after reviewing the result.

The workflow accepts these inputs:

- `branch`: target Wikimedia branch, defaulting to `master`;
- `max_files`: maximum number of Markdown files to modify, defaulting to `20`;
- `dry_run`: list candidates without committing or submitting, defaulting to `true`.

## Command reference

```text
python3 bot.py --help

--repo-dir PATH   Local Wikimedia Git repository (required)
--branch NAME     Gerrit target branch (default: master)
--max-files N     Maximum files per run (default: 20)
--dry-run         Report candidates without modifying or submitting
```

## Development

The bot uses only the Python standard library. A basic validation run is:

```bash
python3 -m py_compile bot.py
```

Before a real submission, always run a dry run and inspect the complete file list. Keep the file cap low when testing new formatting rules.

## License

Released under the [MIT License](LICENSE).
