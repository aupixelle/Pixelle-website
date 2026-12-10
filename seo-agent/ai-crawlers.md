# AI crawler policy (decided 2026-12-11)

Goal: maximum visibility in Google, Bing and AI answers. `public/robots.txt` is
the single source of truth and names every major bot on purpose.

| Group | Bots | Choice | Why |
|---|---|---|---|
| Search engines | Googlebot, Bingbot, Applebot, DuckDuckBot | Allow | Normal search rankings. Google AI Overviews use Googlebot. |
| AI search and answers | OAI-SearchBot, Claude-SearchBot, PerplexityBot, DuckAssistBot, Amzn-SearchBot, MistralAI-Index, meta-webindexer, ExaSearchBot | Allow | These decide whether pixelle.au is cited in ChatGPT search, Claude, Perplexity, DuckDuckGo, Alexa and Meta AI answers. |
| User-triggered fetchers | ChatGPT-User, Claude-User, Perplexity-User, Google-Agent, MistralAI-User, meta-externalfetcher, Amzn-User | Allow | A person asked an AI about Pixelle; blocking them makes the AI say it can't find the site. |
| Training and grounding | GPTBot, ClaudeBot, Google-Extended, Applebot-Extended, CCBot, meta-externalagent, Amazonbot, MistralAI-Training | Allow | A new small brand wants models to know it exists. Nothing on the site is paid or private. |
| Blocked | Bytespider | Disallow | No search or answer benefit; heavy crawling. |

## Cloudflare settings that override robots.txt

Cloudflare can block bots before they ever read robots.txt. Keep these settings:

- **AI Crawl Control > Security**: no crawler blocked except Bytespider (optional).
  On 2026-12-11 these were blocked and were unblocked the same day: ChatGPT-User, Claude-User,
  Perplexity-User, DuckAssistBot, MistralAI-User, Meta-ExternalFetcher, Grok Bot, Manus Bot.
- **AI Crawl Control > Security > Settings (AI bot access)**: Search, Agents and Training all "Allow (do not block)". Set on 2026-12-11; this also removed the managed robots.txt block.
- **AI Crawl Control > Overview > Bot Preference Sync / managed robots.txt**: off.
  When on, Cloudflare prepends its own rules, which on 2026-12-11 disallowed GPTBot,
  ClaudeBot, Google-Extended, Applebot-Extended, ChatGPT-User, Claude-User,
  Perplexity-User and more, and set `ai-train=no`.
- **Security > Bots**: "Block AI bots" off; Bot Fight Mode must not challenge verified bots.

The weekly report checks https://pixelle.au/robots.txt for a "Cloudflare Managed" block
and AI Crawl Control for blocked AI bots, and flags either.
