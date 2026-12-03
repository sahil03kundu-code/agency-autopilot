# Agency Autopilot

A free multi-agent system that runs the everyday work of a small web and app agency.

- **Cost:** ₹0 / $0 a month. Everything runs on free tiers (GitHub Actions, Google Apps Script, Netlify, Cal.com).
- **AI tokens:** none for daily work. Posts, replies, proposals and sites come from templates you control.
  Claude is used only when you choose to (the prompts in `prompts/`), on the plan you already have.
- **One file to edit:** `config/business.yaml`. Search for `CHANGE-ME`.

## The agents

| Agent | What it does | Runs on | When |
|---|---|---|---|
| Content | Plans 14 posts for next week (10:00 and 19:30 daily) and draws an image for each | GitHub Actions | Saturday 12:00 IST |
| Posting pack | Phone page at `<site>/posts/` with copy buttons and image downloads, plus a Saturday email | Netlify + Google Apps Script | Saturday 14:00 IST |
| Posting | Publishes today's approved post via official Facebook, Instagram and LinkedIn APIs | GitHub Actions | Daily 9:00 IST |
| Lead | Quote form on the site scores every enquiry, replies instantly with a WhatsApp booking link, emails you | Netlify Forms | Instantly on each enquiry |
| Digest | One email a day: today's post, new leads, who is waiting on you | GitHub Actions | Daily 9:00 IST |
| Proposal | Drafts a quote from your price book on the lead's issue | GitHub Actions | When you click Run |
| Build | Turns a short `site.yaml` into a fast mobile site | Your laptop or Claude | Per client |
| QA | Checks a site for broken links, mobile tags, speed and SEO basics, plus Lighthouse scores | GitHub Actions | When you click Run |
| Client comms | Fills message templates and gives a one-tap WhatsApp link | Your laptop | Per message |

**You stay in the loop for:** scheduling the week's posts in Meta Business Suite (you can edit or skip any), sales calls, every price,
payments, and checking each site before delivery. Nothing is sent to a client without you.

## Your week

1. **Saturday:** open the posting pack email (or `<site>/posts/` on your phone). In Meta Business Suite › Create post, tick Facebook + Instagram, add the image, paste the caption, schedule at the time shown. About 15 minutes for the week.
   To change a post, edit `content/week-*.yaml` in GitHub before scheduling it.
2. **Every morning:** read the Daily digest email. Post by hand any channel that isn't automated yet (copy the caption, save the image).
3. **When a lead comes in:** you get an email and a GitHub issue. Hot leads already got your booking link.
4. **After a call:** Actions › Proposal › Run workflow. Edit the draft, send it, change the issue label to `stage:proposal-sent`.
5. **Building:** copy `clients/example-clinic`, fill `site.yaml` (or paste `prompts/new-client-site.md` into Claude), run `python agents/build.py clients/<name>`, drag the `dist` folder onto [Netlify Drop](https://app.netlify.com/drop) for a free preview link.
6. **Before delivery:** Actions › QA › Run workflow with the link. Then click through it on your own phone.

Lead stages are issue labels: `stage:new` → `stage:call-booked` → `stage:proposal-sent` → `stage:advance-paid` → `stage:review` → close the issue when paid in full.

## One-time setup (all free, about 2 hours)

1. **This repo.** Keep it private. Settings › Actions › General › Workflow permissions: choose
   *Read and write* and tick *Allow GitHub Actions to create and approve pull requests*.
2. **Config.** Edit `config/business.yaml`: name, city, niche, email, WhatsApp, prices.
3. **Landing page.** On Netlify (free): Add new site › Import from GitHub › this repo.
   Build settings come from `netlify.toml`, so leave them as they are. The site link is set in `site_url`; update it if you rename the Netlify project.
   Put the site link in `site_url` in the config. It redeploys on every change, which also publishes the post images and the posting pack.
4. **Booking link.** Make a free 20 minute event on Cal.com and put the link in `booking_url`.
5. **Lead form (built in, free).** The quote form is on the landing page (`#quote`) and uses Netlify Forms
   (free and unlimited). It scores each enquiry in the browser, shows an instant reply with a WhatsApp booking link,
   and puts the score in the email subject ("🔥 HOT lead: ...").
   Email alerts: Netlify › your project › Project configuration › Notifications › Form submission notifications ›
   Add notification › Email notification › buildnest.stu@gmail.com › form `quote` › Save.
   All enquiries are also listed in Netlify › Forms. (The Google Form + `apps-script/leads.gs` route still works
   if you ever prefer it.)
6. **Weekly email.** In the same Apps Script project add a file with `apps-script/weekly-pack.gs`, run `sendWeeklyPack` once,
   then add a trigger: Time-driven › Week timer › Saturday › 2pm to 3pm.
7. **Company accounts** (in the company's name, 2FA on, you hold the logins): Facebook Page,
   Instagram professional account linked to it, LinkedIn page, Google Business Profile, WhatsApp Business app.
8. **Auto-posting (optional, do it after a week of posting by hand).** Add these under
   Settings › Secrets and variables › Actions, then set the channel to `true` in the config:
   - Instagram: see the Instagram section below. Facebook Page (optional): free app at developers.facebook.com,
     long-lived Page token with `pages_manage_posts`. Secrets: `FB_PAGE_ID`, `FB_PAGE_TOKEN`.
   - LinkedIn: free app at linkedin.com/developers with the *Share on LinkedIn* product. Secrets: `LINKEDIN_TOKEN`,
     `LINKEDIN_AUTHOR_URN` (`urn:li:person:...`). The token expires every 60 days; the digest shows FAILED when it does.
     Posting as a company page needs LinkedIn's Community Management approval, so start with your own profile.

## Optional: fully automatic posting

The pack works with no setup. If you later want posts published with no clicks, follow one of the two sections below,
then set the channel to `true` in `config/business.yaml`.

### Facebook Page + Instagram with one token (free, about 15 minutes)

1. **Facebook Page.** facebook.com/pages/create › "BuildNest Studio", category Website designer.
2. **Link Instagram to the Page.** Page › Settings › Linked accounts › Instagram › Connect › @build.nest.studio.
   Then the same token posts to both, and you can skip the Instagram section below.
3. **Permissions.** In your Meta app › Use cases › Add use case "Manage everything on your Page"
   (keep the Instagram one too).
4. **Token.** Open developers.facebook.com/tools/explorer › pick your app › User or Page: *Get User Access Token*,
   tick `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`,
   `instagram_content_publish`, `business_management` › Generate Access Token › allow the BuildNest Page and Instagram.
5. **Make it long-lived.** Click the ⓘ next to the token › Open in Access Token Tool › *Extend Access Token* › copy the new token.
   Back in the Explorer paste it in the token box, query `me/accounts` › Submit. From the BuildNest Studio entry copy
   `id` and `access_token` (a Page token made this way does not expire).
6. **GitHub secrets.** `FB_PAGE_ID` = the id, `FB_PAGE_TOKEN` = that access_token. Instagram's id is looked up automatically.

### Instagram auto-posting without a Facebook Page (free, about 15 minutes)

Uses the official Instagram API with Instagram Login, so no Facebook Page is needed.

1. **Landing site live first.** Instagram fetches each post image from your site, so finish setup step 3
   (Netlify) and put the real link in `site_url` in `config/business.yaml`.
2. **Professional account.** Instagram app › Settings › Account type and tools › Switch to professional account › Business.
3. **Meta app.** On developers.facebook.com (log in with Facebook) › My Apps › Create app. Pick the use case
   *Manage messaging & content on Instagram*. Business portfolio: skip. Create.
4. **Connect the account.** In the app: Instagram › *API setup with Instagram login* › Generate access tokens › Add account ›
   log in as @build.nest.studio and allow. If Instagram shows a tester invite, accept it in the Instagram app under
   Settings › Website permissions › Apps and websites › Tester invites.
5. **Copy the token** shown next to the account (starts with `IG`). Make sure the permission
   `instagram_business_content_publish` is listed.
6. **Add it to GitHub.** This repo › Settings › Secrets and variables › Actions › New repository secret.
   Name `IG_TOKEN`, value the token. (`IG_USER_ID` is optional; the agent looks it up.)
7. **Test.** Merge a week of posts, wait for Netlify to redeploy, then Actions › Daily › Run workflow.
   The digest issue says `instagram: posted` or shows the error.

The token lasts 60 days. The digest refreshes it every Monday so it keeps working. If it ever says FAILED, repeat steps 4 to 6.
Your app can stay in development mode: it only posts to your own account, which needs no Meta review.

## Free-tier limits

- GitHub Actions: 2,000 minutes a month on private repos. This system uses about 100.
- Google Apps Script email: about 100 emails a day on a normal Gmail account.
- Instagram API: a daily cap on published posts per account, far above the 1 a day used here.

## Rules the agents follow

- Official APIs only. No automated likes, comments, follows, connection requests or DMs. No cold WhatsApp messages.
- No invented results, reviews or client logos in posts. Add real portfolio items to the config only when they exist.
- Nothing posts unless you scheduled it (or switched on a channel's API posting). Nothing reaches a client unless you sent it.

## When the first order arrives

Spend in this order, only when it pays for itself: a domain (about $10 a year), payment links: Razorpay for India and
PayPal, Stripe or Wise for clients abroad (free to open, a small fee per payment), then Google Workspace for a business email.
Until then, take the advance by UPI.

## Try it locally

```
pip install -r requirements.txt
python agents/content.py          # plan next week
python agents/site.py             # build landing page + images into site/
python agents/build.py clients/example-clinic
python agents/proposal.py --client "Sample Dental Care" --tier launch --price 25000
python agents/comms.py preview_ready --client "Dr. Rao" --link https://example.com --phone 919876543210
python agents/qa.py https://your-site.netlify.app
```

## Netlify free credits

The free plan has 300 credits a month. Each update to the live site (a push to `main`) costs 15 credits;
form submissions are free. The Saturday post batch is the only automatic update (about 60 credits a month),
so leave room by batching manual edits. If credits run out, the site pauses until the next month.
