---
title: "MongoDB Atlas for Students: $50 Credit for a CV Project"
description: "What the GitHub Student Developer Pack offers from MongoDB Atlas, how to claim and apply the code, what the free M0 cluster limits are, and a simple way to store counts and alerts from a computer vision project without storing video."
category: "AI Tools"
date: 2026-12-10
updated: 2026-12-23
tags: [mongodb-atlas, github-student-pack, database, free-ai-tools, students, data-storage]
---

Most computer vision projects stop at a video with boxes on it. A project that stores its results and shows them is far more convincing. The [GitHub Student Developer Pack offers page](https://education.github.com/pack/offers) lists "$50 in MongoDB Atlas Credits, plus access to MongoDB Compass and MongoDB University", with a free certification valued at $150. This post covers how to claim it, what the credit does and does not cover, and a small project to put it to use. Offers change, so confirm on the pack page.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/A8h3XKmX7Ps" title="Free MongoDB Atlas credit for students" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: Free MongoDB Atlas credit for students. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

## Do you even need the credit?

Possibly not. Atlas has a free cluster tier (the old M0) that costs nothing and needs no credit. For a student project that stores counts, it is often enough. The credit only matters if you want a paid tier, for example more storage or a cluster that is not subject to the free-tier limits.

These are the free cluster limits, from the [Atlas Free Cluster Limits page](https://www.mongodb.com/docs/atlas/reference/free-shared-limitations/):

| Limit | Value |
|---|---|
| Data storage | 0.5 GB (documents plus indexes) |
| Connections | 500 |
| Throughput | 100 operations per second |
| Data transfer | 10 GB in and 10 GB out per rolling seven days |
| Free clusters per project | One |
| Inactivity | Paused after 30 days with zero connections; you can resume it |

Some features are not available on the free tier, including sharded clusters, private endpoints, the Performance Advisor and `allowDiskUse`. For a counting project none of these matter.

## Claim it

The [MongoDB student page](https://www.mongodb.com/students) describes the offer. In short:

1. Get verified for the [GitHub Student Developer Pack](post:github-student-developer-pack-what-you-actually-get). MongoDB lists the criteria as being enrolled in a degree or diploma program, having a school-issued email or documentation, owning a personal GitHub account, and being at least 13.
2. Go to the MongoDB student page and sign in with your GitHub details to generate an Atlas promotional code.
3. Do not generate the code until you are ready to use it. MongoDB says promotional codes expire if they are not applied within 90 days.
4. Apply it to an Atlas organization. Codes are redeemed at the organization level, and each code can be redeemed once.
5. In Atlas, open your organization's Billing page and click Overview in the sidebar, then **Apply Code**, enter the code and click **Submit**. This needs the Organization Owner or Organization Billing Admin role, per the [Atlas subscription docs](https://www.mongodb.com/docs/atlas/billing/subscriptions/#activate-a-subscription).

Two things to know before you start. First, the student page says you need "a valid credit card or a PayPal account linked to your Atlas account" to redeem the credit, so it is not a no-card offer. Second, the Atlas subscription docs say that if you do not add an activation code within the first 30 days of use, MongoDB charges the card on the account, and card charges are non-refundable. That sentence is written about subscriptions in general and I could not confirm that it applies to the student code in exactly that form, so apply the code early and check the Billing page afterwards.

I could not find an official statement of how long the credit lasts once applied. Forum replies from MongoDB staff give different figures, so check the expiry shown on your own Billing page rather than relying on a number from a blog.

## What happens when the credit runs out

The [Atlas subscription docs](https://www.mongodb.com/docs/atlas/billing/subscriptions/) say that credits are drawn down in the order they appear in the Available Credits table, and that if you run out of credits your organization moves to Elastic Billing, meaning usage is billed to your payment method. Expired credits are moved to a History table. Whether that exact behaviour applies to a student promo code is not spelled out, so treat "my card will be charged for any paid cluster once the credit is gone" as the safe assumption.

The [Atlas billing docs](https://www.mongodb.com/docs/atlas/billing/) also describe what happens to unpaid invoices: after 30 days the organization is suspended and backups stop, and after 60 days it is locked and deployments may be terminated.

## Set a billing alert first

Billing alerts notify someone when a bill exceeds a limit you set in USD. Open the organization's Alerts page from the Alerts icon at the top right of Atlas and set it up before you create anything paid. The thresholds are in the [alert conditions reference](https://www.mongodb.com/docs/atlas/reference/alert-conditions/#std-label-billing-alerts).

## What to store

Store results, not footage. For a people counter, a record could hold:

- Camera name
- Timestamp
- Count in, count out
- Zone name for a dwell alert, and how long someone stayed

One record per camera per minute is 1,440 records a day. That is small, which is the point. It also respects privacy. See [Privacy and Ethics in Camera Analytics](post:privacy-and-ethics-camera-analytics).

## A simple flow

1. Your script counts people from a clip, as in [People Counting with a Line](post:people-counting-line-crossing).
2. Every minute it writes one record to Atlas.
3. A small web page reads the records and draws a chart of busy hours.

Here is the write side in Python. Install the driver with `pip install pymongo`. The connection string comes from an environment variable, not from your code:

```python
import os
from datetime import datetime, timezone

from pymongo import MongoClient

client = MongoClient(os.environ["MONGODB_URI"])
counts = client["cv_project"]["counts"]

counts.insert_one({
    "camera": "entrance",
    "ts": datetime.now(timezone.utc),
    "count_in": 4,
    "count_out": 2,
})
```

And a query that totals people in by hour of day, using an aggregation pipeline:

```python
pipeline = [
    {"$group": {"_id": {"$hour": "$ts"}, "total_in": {"$sum": "$count_in"}}},
    {"$sort": {"_id": 1}},
]
for row in counts.aggregate(pipeline):
    print(row["_id"], row["total_in"])
```

The hour is in UTC, because the timestamps were stored in UTC. Convert when you draw the chart. For dwell records, [zone intrusion and dwell time](post:zone-intrusion-and-dwell-time) and [dwell time in video analytics](post:dwell-time-in-video-analytics) explain what to measure.

That is a complete, honest project: detection, storage and a result a manager can read.

## Common failure points

- **Connection times out.** Atlas only accepts connections from addresses on the project's IP access list. The [IP access list docs](https://www.mongodb.com/docs/atlas/security/ip-access-list/) note that home and office public IPs change over time, so if access stops working, check that your current public IP still matches an entry. Avoid `0.0.0.0/0` outside short tests.
- **Authentication fails.** The database user password in your connection string is not your Atlas login password. Remember to replace the placeholder in the string, and URL-encode special characters in the password.
- **Cluster seems gone.** A free cluster pauses after 30 days with no connections. Resume it from the Atlas page, and export data you care about if you will not use it for a while.
- **Two free clusters needed.** You get one free cluster per project, so make a second project if you want a second one.

## Cautions

- Keep your connection string secret. Use an environment variable and never commit it.
- Limit network access to your own IP while testing.
- Put a budget alert on your account, as above.
- Delete any paid cluster when the project ends.

If you want other student credits for hosting your project, see [Azure for Students](post:azure-for-students-100-dollar-credit-no-credit-card) and [GitHub Codespaces for students](post:github-codespaces-free-for-students-cloud-coding), and [what is actually free for students](post:free-ai-tools-for-students-what-is-actually-free) for the wider picture.

*Last checked: 23 December 2026.*
