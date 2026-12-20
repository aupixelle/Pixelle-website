# SEO agent log

Newest first. One entry per run: date, job, what fired it, what changed, result.

## 2026-12-20 · Rankings, AI visibility and weekly report
- **Fired by:** weekly schedule.
- **Google:** Search Console 13-18 Dec: 7 clicks, about 496 impressions (6-12 Dec revised to 9 / about 780). Brand "pixelle" steady at 2.8. New: "web design logan" at 43, "google business profile agency gold coast" at 55. Still no impressions for Gold Coast target keywords. Townsville and Perth noindex pages gone; Central Coast still showing.
- **Business Profile:** 15 impressions, 1 website click; reviews 1 → 2 (5 stars).
- **AI answers:** Pixelle named in 0 of 8 (same as last week). Marketeam added to `competitors`.
- **Re-optimised:** nothing (no target keyword in the top 10 last week, no lost AI mention).
- **Changed:** `site.yaml` (competitors), reports `weekly-`, `rankings-`, `gsc-`, `ai-visibility-2026-12-20`.

## 2026-12-15 · Blog post (weekly)
- **Fired by:** weekly blog post routine.
- **Topic:** "Do I need a website if I have a Facebook page?", the next queued spoke in
  `small-business-websites` (the homepage spoke is already waiting in PR 12, so this run skipped it).
- **Changed:** `content/blog/do-i-need-a-website-if-i-have-a-facebook-page.json` (new, dated
  2026-12-16), one linking sentence in the pillar's Facebook section, `site.yaml` status,
  `public/llms.txt` guide entry, regenerated blog pages and sitemap.
  Report: `reports/audit-2026-12-15-blog.*`.
- **Result:** build OK; local audit 48 pages, 32 findings, all carried over (28 expected
  `noindex`), none on the new page.

## 2026-12-13 · Rankings, AI visibility and weekly report
- **Fired by:** weekly schedule.
- **Google:** Search Console 6-12 Dec: 7 clicks, about 610 impressions (last week 9 / about 261). Brand "pixelle" up to position 2.5. No impressions yet for Gold Coast, Logan, Ipswich or Springfield target keywords. Noindexed city pages still showing until Google recrawls.
- **AI answers:** Pixelle named in 0 of 8 (web-search method, no API key). Competitors added to `site.yaml`.
- **Re-optimised:** nothing (no keyword ranked last week, so nothing dropped).
- **Changed:** `site.yaml` (competitors), reports `weekly-`, `rankings-`, `gsc-`, `ai-visibility-2026-12-13`.

## 2026-12-11 · Audit and fix (daily)
- **Fired by:** daily schedule.
- **Audit (local build, 47 pages):** 33 findings. 28 are the expected `noindex`
  on out-of-area city pages (decided 2026-12-11). One new: `/about/` has a
  question heading ("Looking for a different Pixelle?") without FAQ schema. The
  rest carried over (`/locations/` false positive, 3 info). Sitemap, `llms.txt`
  and blog pages all in sync. Live site not reachable from the run environment.
- **Changed:** `public/about/index.html` (FAQPage schema from the visible Q&A).
  Reports: `reports/audit-2026-12-11-before.*`, `reports/audit-2026-12-11.*`.
- **Result:** 33 → 32 findings, no new issues.

## 2026-12-11 · Gold Coast push
- **Fired by:** Sid asked to fix the open gaps (no Gold Coast rankings, thin
  blog index, no citations or link plan).
- **Changed:** homepage H1 now says "Gold Coast"; new "Web design across the
  Gold Coast" section with suburbs and internal links; new FAQ on meeting Gold
  Coast clients; Business Profile linked in schema (`sameAs`, `hasMap`); blog
  index intro; first Gold Coast post ("How much does a website cost on the Gold
  Coast?"); blog "Quick answers" now become FAQPage schema; local listings and
  backlink plan in `local-citations.md`.
- **Result:** audit 5 → 4 findings (all low/info). Rankings to re-check in the
  weekly reports.

## 2026-12-10 · Audit and fix (daily, PR #3)
- **Fired by:** daily schedule (run on demand).
- **Changed:** titles on 32 pages, meta descriptions on 6 location pages, blog
  `seo_title` field.
- **Result:** audit findings 43 → 5 (remaining: thin blog index, one
  false-positive FAQ heading, 3 info).

## 2026-12-10 · Windsor.ai connected, baseline data
- **Fired by:** Search Console and Business Profile connected in Windsor.ai.
- **Found:** ~11 clicks / 745 impressions in 28 days, nearly all from brand
  searches; no impressions yet for Gold Coast keywords; `/web-design/` and
  `/social-media/` average positions 9.4 and 8.3; Business Profile has 1 review.
  Report: `reports/baseline-2026-12-10.md`.
- **Changed:** nothing on the site.

## 2026-12-10 · Setup and baseline audit
- **Fired by:** initial setup.
- **Audit:** 42 pages, 0 high-severity findings. 32 titles over 60 characters
  (mostly the " | pixelle" suffix on location pages), 6 meta descriptions just
  over 160 characters, the blog index is thin (242 words), and `/locations/` has
  a question heading without FAQ schema. Report: `reports/audit-2026-12-10.md`.
- **Changed:** nothing on the site yet. The first daily run will pick these up.

## 2026-12-11 · Entity and AI-visibility signals (PR)

- Trigger: Google's AI answer said pixelle.au had no verified website or indexed presence and mixed it up with Pixelle Design (Brisbane).
- Added /about/ (AboutPage schema, business details, "not to be confused with" section), footer About link on every page, `disambiguatingDescription` on the business and organization schema, address (locality only) on the Organization, llms.txt "Which Pixelle is this?" section, sitemap entry.
- Street address stays hidden (Sid confirmed). ABN not on record yet: slot left on /about/ and in local-citations.md.
- Search Console: impressions on at least 16 URLs in the last 28 days, so the site is indexed; the AI answer is out of date.
- Local audit after build: no new issues (expected noindex on 28 city pages).

## 2026-12-11 · AI crawler management and technical check (PR 8)

- Cloudflare AI Crawl Control: AI bot access set to Allow for Search, Agents and Training (Sid chose "allow training"). This unblocked ChatGPT-User, Claude-User, Perplexity-User, DuckAssistBot and others, and removed Cloudflare's managed robots.txt block. Verified live robots.txt.
- Cloudflare Redirect Rule: www to apex 301 (query string kept). Verified.
- PR 8: per-bot robots.txt, content signals, llms.txt note, policy in ai-crawlers.md, non-blocking fonts and deferred 3D script for mobile TBT.
- PageSpeed mobile before: 79 / 94 / 100 / 100, TBT 880 ms.

## 2026-12-14 · Blog post (PR 12)

- Fired by: weekly blog post routine.
- Added "What to put on a small business homepage" (next queued spoke in small-business-websites), a link from the pillar, site.yaml status, llms.txt entry and regenerated blog pages.
- Build OK; local audit shows no findings on the new page.
