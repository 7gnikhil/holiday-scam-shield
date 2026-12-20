# Winter Hacks submission writeup — draft (finish Saturday evening)

## Problem
Holiday-season scams spike in winter: fake parcel fees, gift-card prizes,
account-block threats and refund bait. Most detectors are English-only, so
Telugu and Hindi messages — the ones many Indian users actually receive —
slip through. A verdict in English also fails the user who thinks in Telugu.

## Solution
Holiday Scam Shield: paste any suspicious Telugu, Hindi or English message
and get (1) a verdict, (2) the exact red flags that fired, in plain words,
and (3) one safe next step — all in the message's own language.

## What I built during Winter Hacks (17–20 Dec)
- A verdict engine on AWS Lambda combining a multilingual red-flag rules
  layer (OTP asks, urgency pressure, shortened links, prize/fee bait,
  account-block threats, KYC asks) with a TF-IDF + logistic-regression
  model trained on a subset of my multilingual fraud-message dataset.
- Language detection by script (Telugu / Devanagari / Latin) with verdicts,
  flag explanations and next steps localised in all three languages.
- API Gateway front door, a DynamoDB feedback table ("was this verdict
  right?"), CloudWatch logs, and a mobile-first static page on Amplify.

## AWS services used, and why
- **Lambda + API Gateway:** the verdict API — serverless, scales to zero,
  no server to babysit during a two-day build.
- **DynamoDB:** feedback votes — one table, pay-per-request, fits the
  "collect corrections, retrain later" loop.
- **Amplify:** static hosting for the page with HTTPS out of the box.
- **CloudWatch:** request logs for debugging the demo.

## Prior work this builds on (not built this weekend)
My multilingual fraud-detection research project: frozen MuRIL embeddings
with a per-language logistic-regression head (real-only F1: English 0.952,
Hindi 0.992, Telugu 0.912), shipped as a browser extension. Winter Hacks
turned that research into a small, honest AWS service anyone can open.

## Demo video script (<3 min)
- 0:00–0:25 — Problem: holiday scams in Telugu/Hindi/English, and why
  English-only detectors miss them.
- 0:25–1:40 — Live demo: the three sample messages (parcel fee, gift-card
  OTP, account-block threat) — verdict + flags + safe next step each.
- 1:40–2:20 — Architecture: Amplify → API Gateway → Lambda (rules + model)
  → DynamoDB feedback. Say plainly what runs where.
- 2:20–2:50 — What is next (full MuRIL model behind the same API, the
  shipped extension) and the closing line: final-year student, built solo
  this weekend on AWS.

## Links to fill before submitting
- [ ] Public GitHub repo:
- [ ] Live demo URL:
- [ ] Demo video (YouTube, unlisted):
