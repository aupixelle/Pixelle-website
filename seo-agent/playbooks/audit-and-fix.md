# Playbook: audit and fix (daily)

Goal: find on-page and technical issues across the whole site and fix the ones
that are safe to fix, in one pull request.

1. Read `seo-agent/AGENT.md` and `seo-agent/site.yaml`.
2. Make sure the pages are current: `node scripts/build.mjs`.
3. Run the audit on the built files (works without reaching the live site):

   ```
   pip install -q -r seo-agent/scripts/requirements.txt
   python3 seo-agent/scripts/audit.py --config seo-agent/site.yaml \
     --local public --out seo-agent/reports
   ```

   If the live site is reachable from this environment, also run it without
   `--local` to catch server-side problems (redirects, 404s, slow pages).
4. Compare with the previous `reports/audit-*.json`. Focus on new findings
   and anything rated high or medium.
5. Fix, in this order, staying within the rules in AGENT.md:
   - Broken internal links: point them at the right page.
   - Missing or duplicate titles and meta descriptions: write unique ones that
     lead with the page's target keyword (titles 30–60 characters, descriptions
     70–160). For blog posts, change `title` / `description` in the JSON.
   - Missing alt text: describe the image in a few plain words.
   - Missing or invalid JSON-LD: add the right type (`Service`, `FAQPage`,
     `BreadcrumbList`, `BlogPosting`, `LocalBusiness`/`ProfessionalService`),
     matching the patterns already used on other pages.
   - FAQ content without `FAQPage` schema: add the schema from the visible Q&As.
   - `sitemap.xml` missing a page, or listing one that no longer exists.
   - `llms.txt` out of date with services, prices or pages.
   - Large images: compress or convert to WebP (keep the old file name working).
   - Location pages with no internal links pointing at them: add a link from
     `/locations/` or a relevant nearby page.
6. Leave alone, and list in the PR as "Worth a look": thin content that needs
   real information from Sid, anything that would change prices or claims.
7. Re-run the audit and confirm the findings you fixed are gone.
8. Commit `public/`, `content/` and the new report, update `seo-agent/log.md`,
   and open the PR. If nothing needed fixing, don't open one.
