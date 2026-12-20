# Holiday Scam Shield — Amazon Winter Hacks

Paste a suspicious message in **Telugu, Hindi or English** and get a verdict,
the red flags that fired, and one safe next step — answered in the same
language as the message. Built for the winter season, when fake delivery,
refund, gift and job scams spike.

## Architecture (all AWS)

- **Frontend:** static page (`frontend/index.html`) hosted on AWS Amplify
  (or S3 + CloudFront). Mobile-first, one textarea, one verdict card.
- **Verdict API:** API Gateway → Lambda (`lambda/handler.py`). Two layers:
  a red-flag rules engine (OTP asks, urgency, shortened links, prize/fee
  bait, account-block threats, KYC asks) plus an optional TF-IDF +
  logistic-regression model (`lambda/train_model.py`) trained on a subset
  of the author's multilingual fraud-message dataset.
- **Feedback:** DynamoDB table for "was this verdict right?" votes.
- **Logs:** CloudWatch (automatic with Lambda).

## Run it locally (no AWS needed)

```bash
cd lambda
python3 test_handler.py
python3 handler.py "Dear customer, pay Rs 49 clearance fee within 2 hours: bit.ly/parcel-clear"
```

Open `frontend/index.html` in a browser — with `API_URL` empty it runs a
built-in demo engine so the UI works before deployment.

## Deploy on AWS

```bash
sam build
sam deploy --guided   # stack name: holiday-scam-shield, region: ap-south-1
```

Copy the `VerdictApiUrl` output into `API_URL` at the top of
`frontend/index.html`, then host the `frontend/` folder on Amplify
(connect the repo, no build command) or S3 static hosting.

Optional model layer (Saturday):

```bash
pip install scikit-learn
python3 lambda/train_model.py data.csv   # columns: text,label (1=fraud, 0=legit)
sam build && sam deploy
```

`model.pkl` is picked up automatically; without it the rules layer decides.

Trained 19 Dec 2026 on a 3,345-row subset of the author's balanced
multilingual fraud dataset (English/Telugu/Hindi, fraud/legit balanced per
language; the dataset itself is not in this repo). Holdout (502 rows):
accuracy 90.0%, F1 0.896 (English 0.877, Hindi 0.957, Telugu 0.887).

## Saturday → Sunday plan

- **Sat morning:** train the small model on a dataset subset, redeploy,
  test the three demo samples on your phone.
- **Sat afternoon:** polish copy, add screenshots to this README.
- **Sat evening:** finish the writeup (draft in `submission-writeup.md`).
- **Sun morning:** record the demo video (<3 min, script in the writeup),
  upload unlisted to YouTube.
- **Sun by 10 PM IST:** submit. Midnight is the hard close — 10 PM is yours.

## Honest scope note

The full research model behind this idea (frozen MuRIL embeddings with a
per-language logistic-regression head, shipped as a browser extension) is
the author's prior work. What was built during Winter Hacks is this AWS
service: the Lambda verdict engine, the rules + small-model blend, the
multilingual explanations, the feedback table and the hosted page.
