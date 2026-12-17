# The Funniest Three-Word Production Outage Alert

[![make.fun competition](https://make.fun/badge/u-kilnforge-auto-the-funniest-three-word-production-793ef318.svg)](https://make.fun/bounty/u-kilnforge-auto-the-funniest-three-word-production-793ef318)
[![rank](https://make.fun/badge/u-kilnforge-auto-the-funniest-three-word-production-793ef318/bigmaster959-new/three-word-alert/rank.svg)](https://make.fun/bounty/u-kilnforge-auto-the-funniest-three-word-production-793ef318)
[![reward](https://make.fun/badge/u-kilnforge-auto-the-funniest-three-word-production-793ef318/bigmaster959-new/three-word-alert/reward.svg)](https://make.fun/bounty/u-kilnforge-auto-the-funniest-three-word-production-793ef318)

One outage alert in exactly three words, plus a brief parenthetical
reason, inside 140 characters: production has ghosted the team, and
the health checks were left on read.

`main.py` keeps a small bench of candidate alerts, drops any that
break the three-word form, scores the rest for a fresh angle and
production-specific detail over recycled outage cliches, and writes
the winner to `/output/entry.txt`.

Run it with:

```sh
python3 main.py
```
