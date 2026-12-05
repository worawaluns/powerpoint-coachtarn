# Buffer for IG + TikTok (handoff, 5 Dec 2026)

Ice (page owner, Diary Planner) approved Buffer Free plan for Instagram + TikTok. Facebook stays on our own Graph API flow. Lemon8 stays manual.
Reply to Ice in Thai, short, and follow every rule in skills/diaryplanner-content/SKILL.md (no emoji, arrows, long dashes, middle dots; never ต้อง/ไม่ต้อง; etc.).

## Credentials
- Network secret saved on the environment for `api.buffer.com` and `uploads.buffer.com` (Authorization: Bearer). The proxy injects it. Send `Authorization: Bearer proxy-injected` (dummy). Never ask Ice for the key or print it.
- Key scopes: account:read, posts:read, posts:write, assets:read, assets:write, insights:read. Expires Dec 2027.
- Free plan: 1 key, 3 channels (2 used), 10 scheduled posts per channel at a time. API limits 150/15 min, 600/24 h, 1,000 per channel per 30 days. Uploads 30/min, 300/h. First comment is Essentials only (do IG first comment with our own Graph API after publish, as today).

## Channels (Buffer)
| name | service | channelId |
|---|---|---|
| diaryplanner.th | instagram (Professional, = IG 17841465037375243) | 6b1397a88541f09ecb500120 |
| diary.planner | tiktok | 6b137bd48541f09ecb4ecdae |
Timezone Bangkok. Notifications disabled (automatic publishing).

## API (from developers.buffer.com, copied by Claude in Chrome)
- GraphQL endpoint `https://api.buffer.com` (POST JSON {query, variables}).
- Org id: `{ account { organizations { id } } }`
- Channels: `channels(input:{organizationId}) { id name displayName service type }`
- Upload from URL (needs assets:write+read):
  `POST https://uploads.buffer.com/uploads/url` headers Authorization, Content-Type: application/json, `Prefer: wait=30`
  body `{"url":"https://diaryplanners.com/plan/feed/<date>/<file>","metadata":{"name":"<file with extension>","organizationId":"<org>"}}`
  200 = asset body ready, 202 = `{id,status:"processing"}`; poll `assets(input:{organizationId, ids:[id]}) { edges { node { id status type } } }` (wait 5 s, double, max 60 s) until `ready` (or `failed`). 422 = site refused download.
  Unattached assets are deleted after 7 days.
- Create post:
```
mutation { createPost(input:{
  text: "...", channelId: "...", schedulingType: automatic,
  mode: customScheduled, dueAt: "2026-12-08T03:00:00.000Z",   # UTC
  assets: [{ video: { id: "<assetId>", metadata: { thumbnailOffset: 0 } } }],   # or [{image:{id}}...] ordered
  metadata: { instagram: { type: reel, shouldShareToFeed: true } }   # IG; type post / carousel / story also
  # TikTok: metadata: { tiktok: { title: "..." } }  (title for photo posts; isAiGenerated optional)
  saveToDraft: true   # for tests only
}) { ... on PostActionSuccess { post { id dueAt status } } ... on MutationError { message } } }
```
  ShareMode: addToQueue, customScheduled, shareNext, shareNow. needsApproval is Boolean! in the schema (pass false).
  Video cover: only `thumbnailOffset` (ms frame). Custom cover image URL is rejected. So make the first frame of each clip a cover-quality frame, or pick the offset of the best frame.
  ImageMetadataInput needs altText if metadata is given (otherwise omit metadata).
  Text limits: IG 2,196, TikTok video 2,200, photo 4,000.
- Read: `post(input:{id}) { id status dueAt sentAt externalLink error { message rawError } }`. Status: draft, error, needs_approval, scheduled, sending, sent.
- Edit: `editPost(input:{id, ...})`; delete: `deletePost(input:{id})`.
- Media: image ≤10 MB (jpg/png/webp...), video ≤1 GB (mp4/mov...). Format from metadata.name extension.

## Feed files
make_feed.py already writes public media at https://diaryplanners.com/plan/feed/<date>/ (jpg/png/mp4, no password: functions/plan/_middleware.js exemption). Buffer downloads from there, so Ice never uploads by hand.

## Step 1 (do now): test only, nothing goes live
1. Get org id and channels; confirm the two channel ids above and IG serviceId/username.
2. Upload https://diaryplanners.com/plan/feed/2026-12-05/pinpin-clip.mp4 via uploads/url, wait for ready.
3. createPost with saveToDraft: true on BOTH channels (IG reel + TikTok video), caption = scratchpad-free copy: lines 67-74 of docs/campaigns/caption-pinpin-coming-soon.md at commit 38b9e00 in worawaluns/diary-planner (IG caption must not contain web links; write "ลิงก์ในโปรไฟล์").
4. Read the posts back (status draft). Tell Ice in Thai to open publish.buffer.com Drafts and check the clip, cover frame and caption, then delete the drafts after Ice has looked (deletePost) or leave them if Ice asks.
5. Record results in dec/buffer-handoff.md (append "Test results") and commit + push the kit (explicit paths).

## Step 2 (after Ice approves the test): wire into the daily flow
- Daily trigger trig_01Ff5K7R8iuxKikRoDU4irct (08:00) step 1b sets tomorrow's posts. Add: for every approved post with IG and/or TikTok, upload feed media to Buffer and createPost (customScheduled, dueAt = planner time in UTC, schedulingType automatic). Save Buffer post ids in work/post-status-<month>.json under the day (`buffer: {ig:{post_id}, tiktok:{post_id}}`).
- When a post routed to Buffer, do NOT also post that IG item through our Graph API (no double posts). Existing send_later IG triggers already set (21:00 Dec 5, 10:00 and 10:10 Dec 8) stay on our system unless Ice says otherwise.
- After dueAt: read post status; on `sent` save externalLink to Supabase plan_post_links (project mriwhtgawmmnttwmcatq; one row per month/day/channel, channel only 'fb' or 'ig'; TikTok links go in post-status json) and post the IG first comment with our Graph API on the IG media.
- On `error`: tell Ice with error.message; never retry blindly; check the channel first.
- Keep at most 10 scheduled per channel (Free).
- Add a short "Buffer (IG + TikTok)" section to skills/diaryplanner-content/SKILL.md with the above.
