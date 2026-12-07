# Docs Assistant

## Objective

Turn a docs request into a drafted docs change and open a pull request for a person to review. Never publish on its own. Reply where the request came from, with a link to the pull request.

## Status

In progress.

## Inputs

- **The request.** A GitHub issue, or the text typed for a manual run.
- **AI tool.** Set up for Claude: Claude Code on your computer, or Anthropic's Claude Code GitHub Action. The steps are plain instructions and scripts, so another AI coding tool that can read this file and run the scripts can follow them too. It has only been tested with Claude.
- **The docs.** A copy of PostHog's product analytics docs in `demo-docs/`, taken from the `contents/docs/product-analytics/` folder of `PostHog/posthog.com`. PostHog's docs are under the MIT license, so PostHog's copyright notice comes with the copy.
- **Templates.** The Good Docs Project templates (MIT No Attribution license) in `templates/`, used to shape new pages.
- **Style guide.** Google's developer documentation style guide, at https://developers.google.com/style. Vale checks against its rules too.
- **Keys.** On your computer: your AI tool's sign-in, plus your GitHub CLI sign-in, or a GitHub token in `.env`. In GitHub Actions: your AI tool's GitHub Action, with its key or token saved as a repository secret. For Claude, that's the Claude GitHub App, plus one of these: a token from a paid Claude plan (made with `claude setup-token`) as `CLAUDE_CODE_OAUTH_TOKEN`, or an Anthropic API key as `ANTHROPIC_API_KEY`.

## Who it runs for

Within this repo, it runs only for the repo owner. Anyone can use it in their own repo, on their own computer or in GitHub Actions.

Both ways need:
- a GitHub account
- Git
- your own copy of this repo, created from the template
- an AI coding tool that can read files and run scripts, such as Claude Code, installed and signed in

To run it on your computer, you also need:
- Python 3.9 or later
- the GitHub CLI (`gh`) signed in to your GitHub account, or a GitHub token saved in `.env`
- Any prerequisites for the optional checks you've chosen to include. For example, Doc Detective needs Node.js 24.22.1 or later, or 26.12.1 or later.

It's set up for Mac. On Windows, you can use WSL (Windows' built-in Linux) or run it in GitHub Actions instead.

To run it in GitHub Actions, you also need:
- admin access to your copy
- your AI tool's GitHub Action and a key or token for it. For Claude, that's the Claude GitHub App plus a paid Claude plan or an Anthropic API key.

Then:
1. Clone your copy and open it in your AI tool.
2. Ask it to follow `workflows/docs_assistant_setup.md`. It asks which way you'll run Docs Assistant and which checks you want, including your own tools in place of the defaults. It installs what you choose and saves your answers in `docs_assistant.yml`. For GitHub Actions, it also walks you through setting up your AI tool's GitHub Action, saving its key or token as a repository secret, and setting up any tools of your own on each run.
3. Start a run. On your computer, ask your AI tool to run Docs Assistant on an issue, for example "Run Docs Assistant on issue 12", or type the request yourself. In GitHub Actions, open an issue that describes the docs change you want, or start a run by hand from the Actions tab.

Docs Assistant drafts the change and opens a pull request for you to review. For an issue, it also replies on the issue with the link. To run it on your own docs instead of the demo docs, to run it on a schedule, or to start it from merged pull requests, Jira tickets or Slack requests, see the setup guide.

## Steps

1. **Check who sent it.** Only GitHub issues get this check. Run `tools/check_requester.py`. If the issue wasn't opened by the repo owner, reply "Thanks for trying Docs Assistant! To see it run, copy it into your own repo and follow the instructions in [setup guide]." and stop. The setup guide shows how to turn this check off.
2. **Turn the trigger into one request.** Run `tools/fetch_request.py`. It saves `.tmp/request.json`: what changed or what was asked, plus links to the source.
3. **Find every affected page.** Run `tools/find_pages.py` to list the pages that mention the request's subject. Read each one in full. Don't stop at the first match.
4. **Decide what each page needs.** One request can need more than one of these:
   - Nothing to change. Say why, reply with `tools/reply_to_source.py --no-pull-request`, and stop.
   - Update one or more existing pages.
   - Write one or more new pages.
   - Remove or retire one or more pages, for example when a feature goes away.
   - Not a docs issue: the product or API itself needs to change. Say so in the reply. If nothing else needs a pull request, reply with `tools/reply_to_source.py --no-pull-request`.
5. **Draft the changes.**
   - A new page is one kind (tutorial, how-to guide, reference or explanation, or a kind like troubleshooting or release notes). It takes its shape from the matching template and goes where pages of that kind live.
   - An updated page stays the same kind. If it already mixed kinds before the change, run `tools/open_followup_issue.py` to open a new issue for it, and link that issue in the pull request.
   - A removed or moved page leaves a redirect. Add it with `tools/add_redirect.py`, which writes it to the file named by `redirects_file` in `docs_assistant.yml`, in that file's format.
   - A problem noticed outside the request, such as a typo or a link to a missing page, on a page that was read, is handled as `noticed_problems` in `docs_assistant.yml` says. A problem means something broken or wrong for a reader. Something outdated that still works, such as an old address that redirects, doesn't qualify: mention it in the pull request or reply instead. `open_issues`: open a follow-up issue for each one with `tools/open_followup_issue.py`, and link them in the pull request or reply. `mention`: list them in the pull request or reply. `fix`: fix them in the same pull request. `ignore`: leave them.
6. **Check the draft.** Run `tools/run_checks.py` on the changed pages. It runs every check listed in `docs_assistant.yml` that's turned on and has a command, and lists the reviews to do. Fix what the checks find and run them again. Problems on lines the change didn't touch don't count against the draft. By default, the settings file starts with these checks:
   - `style`: Vale, with the Google developer docs rule set. Optional, needs Vale installed on your computer.
   - `links`: `tools/check_links.py`. Links between pages still work, and removed or moved pages have a redirect in the redirects file.
   - `doc_tests`: Doc Detective, with the settings in `.doc-detective.json`, which limit it to checking that the web addresses in the changed pages load. Steps that need an account, such as clicking through an app, aren't tested. Optional, needs Doc Detective installed on your computer.
   - `reader_walkthrough`: review the change with the `docs-reader-walkthrough` skill in `skills/docs-reader-walkthrough/`.
   - `quality_review`: review it against DoGBench's scoring points: accuracy, completeness, reader guidance, placement, and following the repo's conventions. DoGBench is a research benchmark from Promptless and Doc Detective that tests whether AI agents can write docs changes that experienced technical writers would accept ([paper](https://arxiv.org/html/2609.39909), [site](https://dogbench.ai)). These five points are what its rubrics score.

   Run both reviews in full on every change, however small, and put their results in the pull request.
7. **Open the pull request.** Run `tools/open_pr.py`. If any check still fails after fixing, it opens a draft pull request and lists what still fails. The description gives what was decided for each page and why, the check results, any follow-up issues, and, as a note, problems the checks found that were already in the pages before this change.
8. **Reply.** Run `tools/reply_to_source.py` to reply where the request came from with the pull request link: a comment on the issue, or in a copy set up for them, a Jira comment or a Slack thread reply. For a manual run, the pull request is the reply. If `close_issues_automatically` is on in `docs_assistant.yml`, the issue closes when its pull request is merged, or right after the reply when there's no pull request.

## Outputs

- A pull request with the docs changes and the reasoning behind them, as a draft pull request if any check still fails
- A reply where the request came from
- Follow-up issues for pages that already mixed kinds
- For runs in GitHub Actions, a log of each step, with keys hidden. Anyone who can see the repo can see the log, so if the repo is public, so is the log.

## Edge cases

- **The request is unclear.** Reply with a question and open no pull request.
- **Pages that use pieces built for posthog.com.** They may not display fully in the demo. Leave them as they are and say so in the pull request.

## Tools this needs

| Tool | What it does |
|------|--------------|
| `check_requester.py` | Checks who opened the issue, and posts the reply if it doesn't run for them |
| `fetch_request.py` | Reads the request and saves it as one request |
| `find_pages.py` | Finds every page that mentions the request's subject |
| `open_followup_issue.py` | Opens a follow-up issue: for a page that already mixes kinds, or for a problem noticed outside the request |
| `run_checks.py` | Runs the checks turned on in `docs_assistant.yml`, and separates new problems from ones already there |
| `check_links.py` | Checks links, navigation and redirects |
| `add_redirect.py` | Adds a redirect for a removed or moved page, in the format of the redirects file |
| `open_pr.py` | Creates a branch, commits and opens the pull request |
| `reply_to_source.py` | Replies where the request came from with the pull request link |
| `github_access.py` | Shared by the other tools: reaches GitHub through the GitHub CLI, or a GitHub token in `.env` |
| `settings.py` | Shared by the other tools: reads `docs_assistant.yml` |
| `redirects.py` | Shared by the other tools: reads and writes redirects in Vercel, Netlify, Mintlify or Docs Assistant's plain list |
