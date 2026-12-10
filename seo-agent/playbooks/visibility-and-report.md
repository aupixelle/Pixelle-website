# Playbook: rankings, AI visibility and weekly report (weekly)

Goal: see where Pixelle stands on Google and in AI answers, act on drops, and
write a plain-English summary of the week.

## 1. Google rankings

- Pull Search Console data through the **Supermetrics** connector (data
  source `GW`, Google Search Console; the site is pixelle.au):
  1. `data_source_discovery(ds_id="GW")` to confirm it is authenticated. If it
     isn't, say so in the report and use the fallback below.
  2. `accounts_discovery(ds_id="GW")` to get the pixelle.au site id.
  3. `field_discovery(ds_id="GW")` for the exact field ids for query, page,
     date, clicks, impressions, CTR and position (never guess them).
  4. `data_query` for `last_7_days` broken down by query and by page, with
     `compare_type="prev_range"`, then `get_async_query_results` until done.
     Pass `brand_keywords: "pixelle"` in settings. Save the rows as
     `reports/gsc-<date>.json`.
  Search Console data lags 2–3 days; say so in the report.
- If Supermetrics also has Google Business Profile (data source `GMB`)
  authenticated, pull the location's searches, views, calls, direction
  requests, website clicks and reviews for the same weeks and include them.
  Never reply to reviews or post to the profile from a scheduled run.
- If Supermetrics or its Search Console source isn't available, for each `target_keywords` entry, run a web search for the keyword
  (Australian results) and note whether pixelle.au appears and roughly where,
  and who ranks above. Mark these positions as "spot check", not exact.
- Save `reports/rankings-<date>.json` with keyword, page, position (or null),
  source, and the top 3 competitors seen.

## 2. AI visibility

For each question in `ai_questions`:
- Answer it as an AI assistant would, using live web search, before looking at
  the site. Record whether Pixelle is named, whether pixelle.au is cited, and
  which other businesses are named.
- If `ANTHROPIC_API_KEY` (or an `ant auth login` profile) is available, run
  `python3 seo-agent/scripts/ai_visibility.py --config seo-agent/site.yaml --out seo-agent/reports`
  instead, which does the same through the Claude API and keeps a history.
- Add any business named in two or more answers to `competitors` in
  `site.yaml`.

## 3. Act on drops

Compare with last week's reports. For each keyword that dropped 3+ places or
fell out of the top 10, and each question where Pixelle was named last week and
isn't now, run `playbooks/reoptimise-page.md` for the matching page (at most
two pages per week, so changes can be measured).

## 4. Weekly report

Write `reports/weekly-<date>.md`, under 300 words, in plain English:
- **Headline**: one sentence on the week.
- **Google**: movers up and down, new keywords showing impressions.
- **AI answers**: share of questions where Pixelle was named, changes, who was
  named instead.
- **What the agent did**: PRs opened or merged this week (link them).
- **Next week**: the one or two things that would help most, including anything
  only Sid can do (for example, ask clients for Google reviews, add a real
  project to the portfolio).

Commit the reports and log entry in a PR titled `SEO agent: weekly report (<date>)`
and put the report text in the PR body, so it can be read without opening files.
