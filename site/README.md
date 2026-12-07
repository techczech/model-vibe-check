# Model Vibe Check website

The public site is built with Python and uses the approved round-3 renderer in
`design/vibecheck-site-2026-12/_source/`. The first release records the
December 2026 Spark runs, the Gemini bicycle reruns and earlier comparisons.

## Build and check

From the repository root, use Python 3.10 or later.

```sh
uv venv site/.venv
uv pip install --python site/.venv/bin/python -r site/requirements.txt
site/.venv/bin/python site/build.py
site/.venv/bin/python site/check.py
```

Open `site/dist/index.html`. The build reads the bundled data and needs no
archive checkout or network access. Only `site/dist/` is deployed.

## Add a result

A result records a model, task, set-up and run date. Use a stable result ID and
keep each distinct test item, repeat or grouped run traceable to its source.
Add a record to the canonical archive, then update and run `site/refresh.py`
to include it in the committed snapshot. The importer reads the named run
folders in `ai-creations` and the earlier bicycle and language material.
Run `site/refresh.py --help` to point at checkouts in other locations.

For a one-off result, use an existing record in `site/data/results.json` as
the schema and put one JSON object in `site/data/results/<id>.json`. Include
`id`, `task`, `model`, `family`, `machine`, `engine`, `quant`,
`thinking`, `date` and `source`. Preserve the answer and the exact prompt.
Put any new image in `site/data/media/` and reference it as `assets/<path>`.
Record the judge model with each rating. Add a task in `site/data/tasks.json`
when no existing task uses that prompt, and link it from the tests index.
Label interim runs “In progress” and leave absent measurements empty.

## Redeploy

Cloudflare Pages project `vibecheck`, production branch `main`, custom
domain [vibecheck.semanticmachines.fyi](https://vibecheck.semanticmachines.fyi/).
Build and check the committed revision before uploading. Look up the Bitwarden
secret ID for `CLOUDFLARE_API_TOKEN` in `agentdev` and use runtime injection.

```sh
python3 ~/gitrepos/_SKILLS/skills/estate/bws-secrets-manager/scripts/bws_manager.py run \
  --secret-id "$VIBECHECK_PAGES_TOKEN_ID" --as CLOUDFLARE_API_TOKEN -- \
  /usr/bin/env CLOUDFLARE_ACCOUNT_ID=b6ae5bced06492ee6f0c8f92776804da \
  wrangler pages deploy site/dist --project-name vibecheck --branch main \
  --commit-hash "$(git rev-parse HEAD)"
curl -fLsS https://vibecheck.semanticmachines.fyi/ -o /dev/null
```

[Cloudflare Pages direct upload](https://developers.cloudflare.com/pages/how-to/use-direct-upload-with-continuous-integration/)
`_headers` keeps generated HTML exhibits isolated and blocks external
resources. The exhibit pages also use sandboxed frames.
