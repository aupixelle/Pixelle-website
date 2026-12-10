# Pixelle SEO / AEO agent

An always-on SEO agent for pixelle.au, modelled on the SEO/AEO and Blog agents
that platforms like FOWS run for their clients. It runs on a schedule as Claude
Code sessions in this repository and proposes every change as a pull request,
so nothing goes live until you merge it.

| What it does | How often | You get |
|---|---|---|
| Audits every page (titles, metas, schema, FAQ markup, alt text, links, sitemap, `llms.txt`, image weight) and fixes what it safely can | Daily | A PR when there's something to fix |
| Checks Google positions for your target keywords and whether ChatGPT-style AI answers name Pixelle for your customers' questions | Weekly (Mon) | A weekly report PR in plain English |
| Re-optimises a page when a ranking or an AI mention drops, then re-checks a week later | When fired by the weekly check | A PR per page |
| Writes a blog post in your voice that answers a real customer question, with internal links and FAQ | Weekly (Wed) | A PR; merging publishes it |

Every run is logged in [`log.md`](log.md) and its raw output saved in [`reports/`](reports/).

## Files

- [`AGENT.md`](AGENT.md): the agent's operating manual and rules.
- [`site.yaml`](site.yaml): keywords, AI questions, voice, blog cadence. Edit this to steer it.
- [`playbooks/`](playbooks/): step-by-step instructions for each job.
- [`scripts/audit.py`](scripts/audit.py): site crawler and checker. `--local public` audits the built files with no network.
- [`scripts/ai_visibility.py`](scripts/ai_visibility.py): asks Claude (with live web search) your customers' questions and records who gets named. Needs `ant auth login` or `ANTHROPIC_API_KEY`; optional.

## Run a job by hand

```
pip install -r seo-agent/scripts/requirements.txt
python3 seo-agent/scripts/audit.py --config seo-agent/site.yaml --local public --out seo-agent/reports
```

Or ask Claude Code: "Run the SEO agent's blog-post playbook."

## Making it stronger

- **Google Search Console via Windsor.ai**: the weekly run reads real clicks,
  impressions and positions from the Windsor.ai `searchconsole` connector, and
  Google Business Profile stats from `google_my_business` when connected. If
  neither is connected it falls back to spot-check searches.
- **Reviews and real projects**: the weekly report lists things only you can do;
  these move local rankings more than on-page tweaks.

## Note

This repository is public, so the agent's reports and log are public too. Move
`seo-agent/reports/` to a private repo if you'd rather keep them private.
