# Playbook: re-optimise a page (when a ranking or AI mention drops)

Goal: win back a keyword or an AI mention for one page, then re-check it.

1. Identify the page and what fired this (keyword drop, lost AI mention), from
   the weekly reports.
2. Look at what now ranks or gets named instead: search the keyword / ask the
   question, open the top 3 results and note what they cover that our page
   doesn't (topics, questions answered, prices, proof, freshness).
3. Improve the page, within AGENT.md's rules:
   - Title and meta description lead with the keyword and a clear benefit.
   - The first paragraph answers the searcher's question in plain words.
   - Add the missing sub-topics as short sections, and an FAQ block with
     `FAQPage` schema built from real questions.
   - Make the facts AI assistants quote easy to find and consistent with
     `llms.txt` and the JSON-LD: name, location, services, prices, areas served.
   - Add 2–3 internal links to the page from related pages and posts.
   - Update `llms.txt` if the page's summary there is thin or stale.
   - Update `<lastmod>` for the page in `sitemap.xml`.
4. Run the audit with `--local public`, open the PR, and note in the log:
   "re-check <keyword/question> on <date + 7 days>". The next weekly run checks
   it and reports whether it recovered.
