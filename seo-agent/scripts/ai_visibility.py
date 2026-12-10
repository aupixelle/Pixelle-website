#!/usr/bin/env python3
"""AI visibility check: the "Search + Answers" tracking part of the SEO agent.

Asks an AI assistant (Claude, with live web search) each question your
customers would ask, then records whether your brand / domain is mentioned
or cited, and which competitors show up instead.

Writes:
  reports/ai-visibility-YYYY-MM-DD.json
  reports/ai-visibility-YYYY-MM-DD.md
and compares with the previous run, listing "AI mention lost" and
"AI mention won" events for the agent to act on.

Usage:
  pip install anthropic pyyaml
  ant auth login   # or export ANTHROPIC_API_KEY=...
  python3 scripts/ai_visibility.py --config site.yaml
"""
import argparse
import datetime as dt
import json
import pathlib
import re

import anthropic
import yaml

MODEL = "claude-opus-5-5"
SYSTEM = (
    "You are a helpful assistant answering a consumer's question. Search the web "
    "as needed and answer the way a typical AI assistant would: recommend specific "
    "businesses, products or sources by name where that helps, and cite them."
)


def ask(client, question, location):
    messages = [{"role": "user", "content": question}]
    tool = {"type": "web_search_20260318", "name": "web_search", "max_uses": 5}
    if location:
        tool["user_location"] = {"type": "approximate", **location}
    for _ in range(4):  # continue through pause_turn on long searches
        resp = client.beta.messages.create(
            model=MODEL,
            max_tokens=8000,
            system=SYSTEM,
            output_config={"effort": "low"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            tools=[tool],
            messages=messages,
        )
        if resp.stop_reason != "pause_turn":
            break
        messages = messages + [{"role": "assistant", "content": resp.content}]
    text, cited = [], set()
    for block in resp.content:
        if block.type == "text":
            text.append(block.text)
            for c in getattr(block, "citations", None) or []:
                if getattr(c, "url", None):
                    cited.add(c.url)
        elif block.type == "web_search_tool_result" and isinstance(block.content, list):
            pass  # search results seen but not necessarily cited
    return "".join(text), sorted(cited), resp.stop_reason


def mentioned(names, text, urls):
    hay = text.lower() + " " + " ".join(urls).lower()
    return any(re.search(r"\b" + re.escape(n.lower()) + r"\b", hay) for n in names)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="site.yaml")
    ap.add_argument("--out", default="reports")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config))

    brand = cfg["brand"]
    brand_terms = [brand["name"], *brand.get("aliases", []), cfg["site"]["domain"]]
    competitors = cfg.get("competitors", [])
    questions = cfg.get("ai_questions", [])
    location = cfg.get("ai_location")

    client = anthropic.Anthropic()
    results = []
    for q in questions:
        answer, cited, stop = ask(client, q, location)
        rival_hits = [c["name"] for c in competitors
                      if mentioned([c["name"], c.get("domain", c["name"])], answer, cited)]
        results.append(dict(
            question=q,
            engine=MODEL,
            brand_mentioned=mentioned(brand_terms, answer, []),
            brand_cited=any(cfg["site"]["domain"] in u for u in cited),
            competitors_mentioned=rival_hits,
            cited_urls=cited,
            stop_reason=stop,
            answer_excerpt=answer[:1200],
        ))
        print(f"{'✓' if results[-1]['brand_mentioned'] else '✗'} {q}")

    outdir = pathlib.Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()

    prev_files = sorted(p for p in outdir.glob("ai-visibility-*.json") if today not in p.name)
    prev = {r["question"]: r for r in json.loads(prev_files[-1].read_text())["results"]} if prev_files else {}
    events = []
    for r in results:
        before = prev.get(r["question"])
        if before and before["brand_mentioned"] and not r["brand_mentioned"]:
            events.append(dict(type="ai_mention_lost", question=r["question"], now_naming=r["competitors_mentioned"]))
        if before and not before["brand_mentioned"] and r["brand_mentioned"]:
            events.append(dict(type="ai_mention_won", question=r["question"]))

    share = sum(r["brand_mentioned"] for r in results) / max(len(results), 1)
    data = dict(date=today, engine=MODEL, share_of_answers=share, results=results, events=events)
    (outdir / f"ai-visibility-{today}.json").write_text(json.dumps(data, indent=2))

    lines = [f"# AI visibility: {brand['name']}", "", f"{today} · named in {share:.0%} of {len(results)} answers", ""]
    if events:
        lines += ["## Changes since last check", ""] + [f"- **{e['type']}**: {e['question']}" for e in events] + [""]
    lines += ["| Question | Named | Cited | Competitors named |", "|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['question']} | {'yes' if r['brand_mentioned'] else 'no'} | "
                     f"{'yes' if r['brand_cited'] else 'no'} | {', '.join(r['competitors_mentioned']) or '-'} |")
    (outdir / f"ai-visibility-{today}.md").write_text("\n".join(lines))
    print(f"Named in {share:.0%} of answers. Wrote {outdir}/ai-visibility-{today}.md")


if __name__ == "__main__":
    main()
