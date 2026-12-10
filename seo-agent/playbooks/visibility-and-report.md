# Playbook: rankings, AI visibility and weekly report (weekly)

Goal: see where Pixelle stands on Google and in AI answers, act on drops, and
write a plain-English summary of the week.

## 1. Google rankings

- Pull Search Console data through the **Windsor.ai** connector (connector id
  `searchconsole`, site `sc-domain:pixelle.au` or `https://pixelle.au/`):
  1. `get_connectors` to confirm a `searchconsole` account is connected.
  2. Field ids (checked 2026-12-10; re-check with `get_fields` if a call
     fails): `query`, `page`, `date`, `clicks`, `impressions`, `ctr`,
     `position`. Account: `sc-domain:pixelle.au`.
  3. `get_data` twice, for the last 7 days and the 7 days before, broken down
     by query and page. Save both as `reports/gsc-<date>.json`.
  Search Console data lags 2–3 days; say so in the report.
- Windsor.ai also has `google_my_business` connected (location
  `locations/5997890670600773529`). Pull `impressions`, `call_clicks`,
  `website_clicks`, `direction_requests`, `review_count`,
  `review_total_count`, `review_average_rating_total`, and the top
  `search_keyword` / `search_keyword_value` rows for the same weeks
  and include them in the report. Never reply to reviews or edit the profile
  from a scheduled run.
- If Windsor.ai or its Search Console account isn't available, for each `target_keywords` entry, run a web search for the keyword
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

## AI crawler check

Open https://pixelle.au/robots.txt (built-in browser). If it contains "BEGIN Cloudflare Managed" or any Disallow for a bot that `seo-agent/ai-crawlers.md` allows, flag it at the top of the report.
