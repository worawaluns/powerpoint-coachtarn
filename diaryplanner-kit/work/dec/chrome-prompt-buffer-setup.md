You are working in my own logged-in Chrome. I run a Thai Facebook/Instagram/TikTok page called "Diary Planner". Another Claude (in a cloud session) already plans and prepares all my posts. Every image and video it makes is already online at a public URL like:
https://diaryplanners.com/plan/feed/2026-12-05/pinpin-clip.mp4
https://diaryplanners.com/plan/feed/2026-12-05/pinpin-1.jpg

Goal: prepare my Buffer account (publish.buffer.com) so that the other Claude can schedule my Instagram and TikTok posts through the Buffer API, using those public URLs, with no manual upload by me. Facebook stays on my own system and must NOT be added to Buffer.

Hard rules for the whole task:
- Do not create, schedule, queue, draft or publish any post, story, idea or comment.
- Do not start a paid plan or a trial, and do not enter or change any payment details.
- Do not create an API key / access token yourself, and never type, copy, screenshot or repeat any key, token or password in the chat. I will create the key myself and paste it into a secure form elsewhere.
- Do not connect or disconnect anything other than what each step says. Do not delete channels.
- If a page asks for my password, 2FA code, or a Meta/TikTok consent screen, stop and tell me exactly what to click, then wait for me.
- If something looks different from what this prompt describes, describe what you see instead of guessing.

STEP 1. Look first, change nothing.
Open https://publish.buffer.com and write down:
1. Every channel already connected: display name, network (Instagram, TikTok, Facebook, etc.), account type shown (for Instagram: Business / Creator / Personal), and status (connected / needs reconnect / locked).
2. The organization name shown in Buffer.
3. The account timezone: open Settings (or Preferences / each channel's posting schedule) and note the timezone. It should be Asia/Bangkok (GMT+7).

STEP 2. Connect Instagram (only if it is not already connected and working).
1. Click "Connect a channel" (or "+ New channel") and choose Instagram.
2. If Buffer asks which type, choose Instagram Business (or "Professional"). It connects through Facebook login; that is expected. When Meta asks which Facebook Page and which Instagram account to allow, select the Page "Diary Planner" and its linked Instagram account (Instagram Business account ID 17841465037375243, the Diary Planner account). Allow all permissions Buffer asks for (content publish, insights, comments).
3. If Buffer asks how to publish, choose "Automatic publishing" / "Direct posting", NOT "Notification publishing" / "Remind me".
4. Do NOT add the Facebook Page itself as a Buffer channel, even if Buffer offers it in the same screen. Untick it if it is ticked.
5. After connecting, open the Instagram channel's settings in Buffer and confirm: publishing mode = automatic, and that Reels are supported. Note what you see.

STEP 3. Connect TikTok (only if it is not already connected and working).
1. Click "Connect a channel" and choose TikTok.
2. Log in / approve with the Diary Planner TikTok account (stop and ask me if a login or QR code is needed).
3. If Buffer offers automatic publishing vs. notification, choose automatic.
4. After connecting, open the TikTok channel settings and note any default options (privacy level, allow comments, allow duet/stitch, branded content toggles).

STEP 4. Plan and limits (look only).
Open Settings > Billing / Plan (or "Manage plan") and write down:
1. Current plan name (Free / Essentials / Team).
2. Channels allowed and channels used.
3. Scheduled-post limit per channel on this plan.
4. Whether the plan includes API access, and whether the plan page mentions any API limit.
5. The prices shown for Essentials (monthly and yearly, per channel) and the currency.
Do not click upgrade or start a trial.

STEP 5. Check that Buffer and my files are reachable.
1. In a new tab, open https://diaryplanners.com/plan/feed/2026-12-05/pinpin-clip.mp4 and confirm the video plays without any login or password page.
2. In a new tab, open https://diaryplanners.com/plan/feed/2026-12-05/pinpin-1.jpg and confirm the image shows without any login page.
Report what each tab showed. Do not upload these anywhere.

STEP 6. Find the API key page (do not create a key).
1. Open https://developers.buffer.com (and/or look inside Buffer under Settings > API, Developers, Integrations, or Apps).
2. Find where a personal API key / access token is created. Write down the exact click path and page URL, what the key screen asks for (name, scopes, expiry), and whether the key is shown only once.
3. Stop there. Do not click "Create". I will do it.

STEP 7. Read the API docs and copy the exact details.
On developers.buffer.com, read the getting-started, authentication, posts, media and channel pages. Copy field names and examples VERBATIM (exact spelling and casing) into your report, as code blocks where the docs show code:
a) API endpoint URL and protocol (REST or GraphQL).
b) Authentication: header name, prefix (for example "Authorization: Bearer <key>"), and any other required headers.
c) How to get my organization ID and list channels with their channel IDs, network and type. Give the exact query/request and an example response.
d) How to create a post on ONE channel that is scheduled for a specific date and time. Include the full example request, plus:
   - the field for the caption/text;
   - the field and format for the scheduled time, and how the timezone is handled (UTC? channel timezone?);
   - the field to choose "schedule at exact time" vs "add to queue" vs "publish now" vs "draft";
   - how to attach a VIDEO by public URL (not file upload), and the field for a video cover/thumbnail image (by URL, or by time offset);
   - how to attach one or several IMAGES by public URL (Instagram carousel up to 10 images, TikTok photo post);
   - Instagram-specific fields: post type (Reel, feed post, carousel, story), "share Reel to feed", first comment, location, collaborators if any;
   - TikTok-specific fields: title, privacy level, allow comments / duet / stitch, auto-add music, branded-content / AI-generated disclosure if any.
e) How to read a post after creation: status values (scheduled, sending, sent, error), the error message field, and the field with the final published link / external ID once it is live.
f) How to delete or update a scheduled post before it goes out.
g) Media URL requirements: allowed formats, max file size, video length limits per network, aspect ratio rules, whether the URL must end in .mp4/.jpg, and whether Buffer downloads the file right away or at publish time.
h) Rate limits for the API, and any Free-plan restrictions for the API.
i) The Buffer MCP server URL and how it authenticates (only note it, do not connect it).
If any page fails to load or a detail is not documented, say so explicitly for that item.

STEP 8. Report back in ONE message, in this order:
1. Channels (after your changes): name, network, account type, publishing mode, and channel ID if it is visible in the docs response example or in the Buffer URL when the channel is selected (the URL often looks like .../channels/<id>/...).
2. Organization name and timezone.
3. Plan info from step 4.
4. File reachability from step 5.
5. API key click path from step 6.
6. All doc details from step 7, quoted exactly, item by item (a to i).
7. What you changed, and anything you could not do or could not find.
