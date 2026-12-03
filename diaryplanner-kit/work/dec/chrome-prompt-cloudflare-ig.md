You are working in my own logged-in Chrome on dash.cloudflare.com. Goal: let Instagram (Meta) download video files from my site diaryplanners.com, so the Instagram API can publish Reels from URLs like https://diaryplanners.com/plan/v07.mp4. Right now Instagram cannot fetch any file from this domain (images and videos), while the same videos from other sites work. The site is a Cloudflare Pages project on the diaryplanners.com zone.

Step 1: look first, change nothing. Open the diaryplanners.com zone and write down the current value of each of these:
- Security > Bots: Bot Fight Mode (on/off), Super Bot Fight Mode settings if shown, "Block AI bots" / AI Crawl Control / AI Scrapers and Crawlers setting, and whether Meta / facebookexternalhit / Meta-ExternalAgent are blocked there.
- Security > Settings: Security Level, Browser Integrity Check, Challenge Passage, "I'm Under Attack" mode.
- Security > WAF: every custom rule and rate limiting rule (name, expression, action).
- Scrape Shield: Hotlink Protection (on/off).
- Security > Events: filter the last 24 hours for user agents containing "facebookexternalhit" or "meta" or "instagram", or paths ending in .mp4, and note any blocked or challenged requests (action and which rule/feature did it).
- Workers & Pages > the diaryplanners project > Settings: any Access policy or password protection.

Step 2: fix, as narrowly as possible.
- If Hotlink Protection is on, turn it off.
- If "Block AI bots" / AI Crawl Control blocks Meta crawlers, set Meta's crawlers (facebookexternalhit, Meta-ExternalAgent, Meta-ExternalFetcher) to Allow, or turn the AI bot blocking off if per-bot control isn't available.
- If a WAF custom rule or Security Level/Browser Integrity Check blocks or challenges these requests, add a WAF custom rule at the top named "Allow Meta media fetch": expression (http.request.uri.path wildcard "/plan/*.mp4") or (http.request.uri.path wildcard "/plan/feed/*") , action Skip, skipping all remaining custom rules, rate limiting rules, Security Level, Browser Integrity Check, and Super Bot Fight Mode if offered.
- If Bot Fight Mode (free plan) is on, note that it cannot be skipped by a rule. Turn it off only if Security > Events showed it blocking Meta / .mp4 requests; otherwise leave it on and say so.
- Do not touch DNS, SSL, Pages builds, deployments, billing, or anything not listed here.

Step 3: report back a short list: what each setting was, what you changed, and what you left alone and why.
