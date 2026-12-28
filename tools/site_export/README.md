# Site export: industry models on fluidfabric.eu

The industry library on the website (`/consulting/phoenix/industry-models/`, one page per live industry) renders only
from the JSON these tools compile from the packs: **site contract v1**. You work only in this repository; every push
that changes what the site shows reaches the website as one pull request that a maintainer approves.

| File | What it does |
|---|---|
| `build_site_bundle.py` | Compiles every pack with a `site` block into `OUT/data/industries/` (registry, then one folder per industry) |
| `check_site_bundle.py` | Stage 1 checks: schema (the public allowlist), references, a scan for private detail, byte-identical recompile, budgets, readiness to go live, no preview data in production, evidence templates, live link ids |
| `schemas.py`, `schema/v1/` | The JSON Schemas. Every object refuses fields it does not list, so **this file decides what may be published**: changes need a maintainer |
| `parity_fs.py` | Rebuilds the website's former single file and compares it with a saved copy (the proof the move lost nothing) |
| `../../site/teasers.yaml` | Tiles for industries with no pack yet |
| `../../.github/workflows/site-export.yml` | Runs all of this on pull requests and hands the files to the website after the pack checks pass on main (a call from the last job of `validate.yml`; no `workflow_run`) |

## What each industry controls

Its `industry.yaml` (`workbench/<pack>/industry.yaml` today) carries a `site` block:

- `status`: **hidden** (nothing leaves the repository; the default for a new pack), **teaser** (a tile with a badge),
  **preview** (all files, shown on the website's branch previews only; a tile on production only if `badge` is set),
  **live** (all files on production, its own page and site search entries). Any status change needs a maintainer.
- `group`: **vertical** (an industry; the default) or **horizontal** (a capability that runs across industries, such as
  CVM and Marketing: its sectors are a universal core plus the industries it overlays). The registry (`index.json`) and
  `industry.json` carry it; the website shows horizontals as their own labelled group. Teasers are verticals. A
  horizontal's products also carry `kind` (`anchor`, `core` or `overlay`) and `scope` (`universal` or a sector id), read
  from each contract's labels `product-kind` and `industry-scope`; vertical packs' products carry neither.
- `lifecycle_view` (horizontals only; default `true`): whether the library offers the customer lifecycle ring view
  (`#<id>--lifecycle`, and its "See it as the customer lifecycle" link) beside the Core and Rings landing. `false` keeps
  the horizontal to Core and Rings alone (the contact-centre horizontal). `industry.json` carries it as `lifecycleView`
  on every horizontal; a vertical carries nothing, and setting it on one fails the compile.
- `industry_id` (permanent: the first part of every link, e.g. `#fs--retail-banking`), `slug`, `name`, `order`, `icon`,
  `line`, `seo` (title and description; `{products}`, `{sectors}`, `{domains}`, `{useCases}` and `{name}` are filled in).
- `copy`: the words the explorer uses for this industry (search hint, deep-dive labels, calls to action). The keys are
  in `COPY_KEYS` in `build_site_bundle.py`. `notice` is a warning that stands above the explorer on every view of the page; its first
  sentence is shown in bold.
- `featured.deep_dives`: the products that get the six-facet deep dive.
- `regulations`: ids in the website's compliance canon, with evidence templates per article, or the industry's own
  regulations (`short`, `scope`, and `asks` with `ref`, `ask`, `status`, `evidence`). Templates take facts from the deep
  dive's contract, such as `{region}`, `{denied}`, `{pii}`, `{columns}`, `{dq}` or `{deny}` (`FACTS` in `check_site_bundle.py`).
- `papers`: the Library papers the page offers.

Domains may carry `link_id` (the id in shared links, when it differs from the repository id) and sectors may name the
`gap` their page shows. Values need a `currency` at the top of the file.

## Adding an industry

1. Build the pack. Its industry.yaml starts at `status: hidden`.
2. Open a pull request. The pack checks and the site checks run; the run summary shows what the site would receive.
3. Set `status: preview` and merge. A data pull request opens on the website; its branch preview shows the full explorer.
4. Review on the preview. Fix copy, icons or ids here; each push updates the same data pull request.
5. Set `status: live` and merge. The data pull request is marked "new on the site: needs approval"; a maintainer approves.
6. From then on every change to the pack reaches the site the same way.

The website must know every icon key an industry uses (`ICON` in the website's library builder, in the website repository) and every
canon regulation id (its compliance content, in the website repository); its unit tests check both.

## Run it

```bash
python tools/site_export/build_site_bundle.py --out dist/site --mode production
python tools/site_export/check_site_bundle.py
python -m pytest tests/test_site_export.py -q
```

To refresh the website by hand (until the GitHub App exists): compile in preview mode and copy
`dist/site/data/industries/` over the website's `data/industries/`, then open a pull request there.

To review a **hidden** pack on a local or branch preview without editing its industry.yaml, override its status in the
preview build only. `--status-override PACK=STATUS` (repeatable; `PACK` is the pack folder or the industry id; `STATUS`
is hidden, teaser or preview, never live) changes nothing in production mode, where it is ignored with a note, so a
production build and the data pull request never see it:

```bash
python tools/site_export/build_site_bundle.py --out dist/site-preview --mode preview --status-override cvm-marketing=preview
python tools/site_export/check_site_bundle.py --status-override cvm-marketing=preview   # the same pack through every check
```

## The GitHub App (once, by a maintainer)

The workflow's own token cannot write to another repository. About 15 minutes; the key is never shared with an AI agent.

1. GitHub: the **owning** organisation, **Settings → Developer settings → GitHub Apps → New GitHub App**.
2. Name it (for example *FLUID site export*); homepage `https://fluidfabric.eu`; under **Webhook** untick **Active**.
3. Repository permissions: **Contents: Read and write**, **Pull requests: Read and write**; nothing else.
4. **Only on this account**, then **Create GitHub App**. Note the **App ID**; under **Private keys** press **Generate a private key**.
5. **Install App** on the organisation, **Only select repositories**: the fluidfabric.eu website repository.
6. In this repository, **Settings → Environments → New environment**, name it `site-handover`. Under **Deployment branches
   and tags** choose **Selected branches and tags** and add `main`; tick **Required reviewers** and add a maintainer.
   In that environment add the secrets `SITE_APP_ID` (the App ID) and `SITE_APP_PRIVATE_KEY` (the whole `.pem` file), not
   as repository secrets: only the hand-over job can then read them, and only for main after a reviewer approves.
   Then delete the downloaded `.pem` or move it to a password manager.
7. In **Settings → Secrets and variables → Actions → Variables** add the repository variable `SITE_REPOSITORY_NAME`: the
   website repository's name, without the owner (the owner is this repository's owner, and the App must be installed on
   it). The name is not hard-coded in the workflow, so the website repository can stay private and unnamed here.

If a secret or the variable is missing the hand-over job reports "Hand-over is off" and succeeds. It runs only for a push
to main (called from `validate.yml` after every check passed) or a manual run from main with `dry_run` off. Its token
permission is `contents: read`; the App token does the work in the website repository, and the push carries that token for
that one command only (it is never stored in git's configuration).

The hand-over job then opens the data pull request after each push to main that changes what the site shows.
