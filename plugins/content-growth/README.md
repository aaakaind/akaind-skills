# Content & Growth

Three [Claude](https://claude.com/claude-code) skills for making content that earns attention and getting it out the door without embarrassing anyone — part of the [AKA IND](https://akaind.ca) skills marketplace. MIT-licensed.

The common thread is refusing the generic. Content that could have been written about any brand by anyone gets scrolled past; automation that can post without a human sign-off eventually posts the wrong thing; a book that pads to its page count or reads like a template gets returned. These skills encode the craft and the guardrails against all three.

| Skill | What it does |
|---|---|
| `social-content-engine` | Write scroll-stopping social content for Reels, TikTok, Shorts, X, LinkedIn, Pinterest and Threads — hook-first concepts, seamless looping video, pattern-interrupt openers, one-shoot-to-many-assets splits, captions, and shot-list CSVs — with a voice gate that strips the tells of AI-generated copy. |
| `social-program-orchestrator` | Run a social program end to end — strategy, calendar, generation, staging, scheduling, measurement — across channels and brands, with a draft-first approval gate so nothing goes live without an explicit yes. Uses Postiz (open source) as the example publishing tool, with a mapping to swap in any scheduler; includes a dry-run-by-default queue helper. |
| `print-book-writer` | Write a full nonfiction book in a natural human voice, fact-check it with an independent agent, measure its style against human baselines, and typeset a print-ready interior PDF and wrap cover at an exact page count. |

## Install

```
/plugin marketplace add aaakaind/akaind-skills
/plugin install content-growth@akaind
```

Skills are model-invoked: Claude activates the right one when your request matches its description — e.g. "write a looping reel for this build," "plan and schedule my month of posts," "what's my best performing content," "write a 100-page guide and make it print-ready." You can also copy any single skill folder from `skills/` into your `~/.claude/skills/` directory.

## License

MIT — see [LICENSE](../../LICENSE). By AKA IND Technologies Inc., released through AI² Lab.
