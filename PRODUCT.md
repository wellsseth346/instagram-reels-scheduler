# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Social media managers and creators who manage Instagram accounts and need to schedule Reels in advance so posts go out at a chosen date/time without manual intervention.

## Product Purpose

A web app that schedules and auto-publishes Instagram Reels automatically. The user provides a caption, a public HTTPS video link, and a publish date/time; the app converts the video to Instagram's required format (9:16, MP4, faststart via ffmpeg) and publishes it through the Instagram Graph API at the scheduled moment. A background scheduler runs every minute to publish overdue posts. Success means Reels publish on time with no manual upload step.

## Positioning

Auto-publish via HTTPS links — no direct file upload. The user hosts their video on any public HTTPS service (GitHub Pages, Cloudflare R2, Supabase Storage, or any direct .mp4 link) and the app handles conversion and publishing. This differs from schedulers that require local file uploads or manual publishing.

## Operating Context

Workflows, environments, tools, documents, materials, and rituals that are factual parts of using or evaluating the product:

- Host a video on a public HTTPS link ending in .mp4 (GitHub Pages, Cloudflare R2, Supabase Storage, or similar).
- Configure a Facebook/Instagram Developer app with the Instagram Graph API product and generate an access token with `instagram_content_publish` permission.
- Set environment variables (`APP_ID`, `APP_SECRET`, `INSTAGRAM_ACCOUNT_ID`, `ACCESS_TOKEN`) in `.env`.
- Run the FastAPI server (`python -m uvicorn main:app --reload`) and the background scheduler (`python scheduler.py`) in parallel.
- Use the web UI to schedule, list, edit, or cancel posts; view stats, calendar, and library.
- Convert the Instagram account to a Professional/Creator account before connecting.

## Capabilities and Constraints

Confirmed functionality:

- Schedule a Reel: caption, HTTPS video link, publish date/time.
- List all scheduled posts with status (agendado, publicado, erro).
- Edit or cancel a post before publication.
- Automatic scheduler publishes overdue posts every minute.
- ffmpeg converts video to Reels format (9:16, MP4, faststart).
- Dashboard with publishing statistics by day and status.
- Monthly calendar view of scheduled posts.
- Library grid of video thumbnails.
- Responsive design: mobile (<900px) uses a sticky header + bottom tab bar; PC (≥900px) uses a fixed left sidebar + 60px header.
- Light/dark mode support (Apple-inspired design tokens).
- Accessibility: skip link, `prefers-reduced-motion` support, focus-visible outlines.

Technical constraints:

- Videos must be hosted on a public HTTPS link; Instagram cannot access localhost.
- No direct file upload — only external HTTPS links.
- Instagram access token expires; a new 60-day token must be generated for production.
- Requires ffmpeg installed and on PATH for video conversion.
- Requires an Instagram Professional account and a Facebook Developer app with Instagram Graph API.

Terminology: Reel, agendamento (scheduling), post, publicação (publishing), legenda (caption), access token, APP_ID, APP_SECRET, INSTAGRAM_ACCOUNT_ID.

Explicitly undecided product facts: none confirmed beyond the scope above.

## Brand Commitments

Apple-inspired design world: SF Pro Display for headings, SF Pro Text for body, light/dark mode token system, blue primary (#0066cc / #0071e3), rounded pill buttons and inputs, bottom tab bar on mobile, fixed sidebar on desktop. Source: `static/style.css` (tokens derived from DESIGN.md analysis). No other name, voice, or identity constraints were established as binding.

## Evidence on Hand

Real content and assets:

- `README.md` — feature list, install instructions, project structure, layout description, limitations, troubleshooting.
- `static/style.css` — complete design system (tokens, components, mobile/PC breakpoints, dark mode).
- `static/app.js` — browser logic.
- `templates/{agendar,lista,painel,calendario,biblioteca}.html` — five UI pages.
- `main.py`, `scheduler.py`, `database.py`, `models.py`, `instagram_api.py`, `ffmpeg_helper.py` — backend implementation.
- `demo-iphone.html` — iPhone frame preview demo.

Absences future work must not fabricate: no real testimonials, customer names, benchmark data, or pricing claims exist in the project.

## Product Principles

1. Publish automatically, never manually — the scheduler runs in the background so the user does not have to remember to post.
2. Keep the video workflow external — the app never hosts or transcodes user files locally beyond ffmpeg conversion; users own their video hosting.
3. Respect platform limits — work within Instagram Graph API constraints (token expiry, Professional account, HTTPS-only video URLs).
4. Mobile-first responsive layout — the bottom tab bar and sticky header are the primary mobile navigation; desktop adds a sidebar without changing behavior.
5. Accessibility is baseline — skip links, reduced motion, focus outlines, and dark mode are required, not optional.

## Accessibility & Inclusion

Skip link for keyboard users, `prefers-reduced-motion` respected, focus-visible outlines on interactive elements, light/dark mode support. No product-specific accessibility standard beyond these was established.
