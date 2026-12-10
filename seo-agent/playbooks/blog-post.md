# Playbook: blog post (weekly)

Goal: publish one genuinely useful post a week that answers a question Pixelle's
customers search for, in Pixelle's voice, and links into the service pages.

1. Read `seo-agent/AGENT.md`, `seo-agent/site.yaml` (voice, topic pool) and the
   existing posts in `content/blog/` so you don't repeat a topic.
2. Pick the topic: **first, the next spoke with `status: queued` in
   `topic_clusters`, in the order listed** (see "Writing a spoke" below). Only
   when no spoke is queued, prefer a question from Search Console queries with
   impressions but no matching page, then a question from `ai_questions` where
   Pixelle isn't named, then `blog.topic_pool`. Check with a web search what
   currently ranks for it and what those pages miss.
3. Write the post (900–1,400 words) for a busy Gold Coast small-business owner:
   - Write a 40–60 word direct answer to the headline and save it in the
     `answer` field. The build shows it right under the `<h1>`. This is what AI
     assistants and Google quote, so make it complete on its own.
   - Answer the question directly in the first two sentences of the body too.
   - Use a `<table>` (with `<thead>`) for any comparison, prices or timeline,
     `<ol>` for steps, and end with `<h2>Key takeaways</h2>` as a `<ul>` of
     4–6 one-line points before "Quick answers".
   - Include something only Pixelle can say: its own prices from `llms.txt`,
     its process, or a measurement you made yourself (say what and when). Never
     invent case studies, client names, statistics or results. If a post needs
     real numbers from Sid, write it without them and list what's missing in
     the PR.
   - `<h2>` sections phrased as the questions people ask; short paragraphs;
     a list or table where it helps.
   - Local, concrete examples (Gold Coast, Brisbane, Logan, Ipswich, Springfield).
   - 2–4 internal links to the relevant service or location pages, plus
     `/#contact` once near the end.
   - A short "Quick answers" section at the end: `<h2>Quick answers</h2>`, then
     3–4 `<h3>` questions each followed by a one-paragraph `<p>` answer. The
     build turns this into FAQPage schema automatically.
   - Only facts from `public/llms.txt` about Pixelle's services and prices.
     General facts about Google and the web must be current: check them with a
     web search and don't state anything you couldn't verify.
4. Save it as `content/blog/<slug>.json` with the fields the CMS uses:
   `title` (main keyword near the start, under 60 characters), `description`
   (about 150 characters), `date` (the planned publish date, yyyy-mm-dd),
   `answer` (40–60 words), `cluster` and `pillar` (see below),
   `image` (`""` unless you have a suitable licensed image), `image_alt`,
   `body` (HTML: `<p>`, `<h2>`, `<h3>`, `<ul>`, `<a>`), `draft: false`.
5. Run `node scripts/build.mjs`, then the audit with `--local public`, and fix
   anything it reports for the new page. Commit the generated `public/` files
   too; the GitHub Action rebuilds after merge and will find nothing to change.
6. Add the post to `public/llms.txt` if that file lists blog posts.
7. Open a PR titled `SEO agent: blog post (<date>): <title>`. Merging it
   publishes the post. Put the first paragraph and the outline in the PR body so
   Sid can judge it quickly, and note any claim worth double-checking.

## Writing a spoke

`site.yaml` → `topic_clusters` lists each guide's pillar and its spokes in
publishing order. For the next queued spoke:

- Use its `title`, `slug` (as the file name), `keyword` and `angle`.
- Set `"cluster"` to the cluster name (for example `small-business-websites`)
  and `"pillar": false`. The build then adds the "Part of" line, the
  "More in this guide" list and the schema links automatically, and the pillar
  lists the new spoke on its next build.
- In the first paragraph, link to the pillar with descriptive anchor text
  (for example "our complete guide to small business websites"). In the body,
  link to at least one published sibling spoke where it genuinely helps, using
  its topic as the anchor text, never "click here".
- If the new spoke answers something the pillar only touches on, add one
  sentence with a link to the spoke in the matching pillar section.
- Set the spoke's `status: published` in `site.yaml` in the same PR.

