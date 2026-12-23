---
title: "Azure for Students: $100 Credit Without a Credit Card"
description: "What Azure for Students gives you: the $100 credit, who qualifies, the free services and their limits, what happens when the credit ends, and how to use it on a computer vision project."
category: "AI Tools"
date: 2026-12-07
updated: 2026-12-23
tags: [azure-for-students, github-student-pack, free-cloud, cloud-credit, students, free-ai-tools]
---

Cloud credit is one of the most useful student perks, because a real deployment teaches more than a tutorial. Azure for Students gives you $100 in credit, no credit card, and a list of free services. It also has rules that catch people out: the credit runs for 12 months, it can be used up fast, and when it is gone your resources go with it. This post covers the offer as Microsoft describes it, step by step, with the limits.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/fXs54znEfqY" title="Azure for Students: free credit, no card" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: Azure for Students: free credit, no card. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

## Who can get it

The GitHub Student Developer Pack lists this offer as free access to 25+ Azure services plus $100 in credit, [for students aged 18 and over, with no credit card required](https://education.github.com/pack/offers). Microsoft's [Education FAQ](https://learn.microsoft.com/azure/education-hub/faq) gives the exact rules:

- You affirm that you are a full-time student at an accredited, degree-granting, two-year or four-year institution.
- You verify your academic status through your school email address.
- It is one Azure for Students subscription per person. It cannot be transferred or combined with another offer.
- It is not for use in a MOOC or in professional training from for-profit organisations.

The offer is available in the more than 140 countries where Azure is sold, but not in the US Government or Azure Germany clouds, according to the [offer terms](https://azure.microsoft.com/en-us/free/free-account-students-faq/).

If you are 13 to 17, the 18+ offer is not for you. The GitHub pack lists a separate [Azure offer for ages 13 to 17](https://education.github.com/pack/offers) with six named services (App Service, Functions, Notification Hubs, a MySQL database, Application Insights and Azure DevOps) and no credit amount. Microsoft's FAQ calls this one Azure for Students Starter. It says there is no credit card and no time limit, and that you can upgrade to pay-as-you-go whenever you want. One thing I could not reconcile: GitHub says 13 to 17, while the Microsoft FAQ says 13 or older in the US and 16 or older elsewhere. Read the Microsoft page for your country before you sign up.

## Get it, step by step

1. Check you meet the rules above. A bootcamp or an online course platform does not count.
2. Open [Azure for Students](https://azure.microsoft.com/en-us/free/students) and sign in. Use your school email for the verification, because that is how Microsoft confirms your status.
3. Finish the sign-up. No card is asked for, so the $100 cannot turn into a surprise bill.
4. Check your balance in the [Azure Sponsorships portal](https://www.microsoftazuresponsorships.com/). Microsoft says this is where you see how much of the $100 is left.

If your school email is not accepted, the pages I read do not give a fix. Try the sign-up again with the exact address your school gave you, and if it still fails, ask your school IT office what domain it uses for student mail.

Unrelated to cost: you may get an invoice from Microsoft. The FAQ says you do not have to pay it, because the usage is covered by the credit.

## What the credit can and cannot do

- **Time limit.** $100 within 12 months. [Unused credit does not carry over](https://azure.microsoft.com/en-us/free/free-account-students-faq/) to later months.
- **Marketplace.** The credit [cannot be used on Azure Marketplace offers](https://learn.microsoft.com/azure/education-hub/faq).
- **Purpose.** The terms limit use to education, teaching, non-commercial research, and building, testing and demonstrating software for those purposes. It is not a place to run a paid product. If you want paid work, see [Freelancing in Computer Vision](post:freelancing-in-computer-vision).
- **Windows.** You can run Windows 10 and 11 virtual machines without a separate Windows 11 Enterprise licence.
- **Software.** The subscription also gives access to developer software such as Visual Studio Code, Visual Studio Community and SQL Server Developer through the Azure Education Hub, while the subscription is active.

## Free services that do not touch the credit

Microsoft's [student page](https://azure.microsoft.com/en-us/free/students) lists services that stay free at set amounts. These are the ones that matter for a small vision project:

- **Azure Functions:** 1 million requests.
- **App Service:** up to 10 web or API apps, 1 GB storage, 1 hour per day of compute.
- **Container Apps:** 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests.
- **Azure SQL Database:** 100,000 vCore seconds per month and 32 GB storage.
- **Cosmos DB:** 1,000 RU/s throughput and 25 GB storage.
- **Azure DevOps:** 5 users and unlimited private Git repos.

Some others are free only for the first 12 months: 750 hours each of the B1s, B2pts v2 and B2ats v2 virtual machine sizes, a Container Registry (1 Standard registry, 100 GB), and 750 hours of PostgreSQL or MySQL on the B1MS size with 32 GB storage. Azure Vision gets 5,000 transactions each on its S1, S2 and S3 tiers for 12 months. The page says some of these free amounts apply only to new Azure customers.

The App Service limit of 1 hour per day is worth noticing. It is fine for a demo you show now and then, but not for something that must answer all day.

## What happens when the credit ends

This is where students lose work, so read it before you build.

- If you use up the $100 early, or reach 12 months, Microsoft's FAQ says you can [renew or upgrade to pay-as-you-go](https://learn.microsoft.com/azure/education-hub/faq). If you do nothing, the products you deployed are decommissioned and you lose access. You have 90 days from the end of the free subscription to upgrade.
- The wording differs a little between pages: one says the subscription is disabled, another says it is cancelled. Treat both as "your resources stop".
- To renew after 12 months, you sign up for the offer again. Microsoft says it emails you a reminder before your anniversary, and that you can keep renewing while you are a student.
- The terms also say resources may be removed if a subscription is inactive for more than 90 days.

Export anything you care about, such as models, code and results, to GitHub or local storage well before the end date.

## Do not rely on a budget to stop spending

Set a budget alert on day one, but know what it does. Microsoft's [budget tutorial](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets) says that when a threshold is reached, notifications are sent, but "resources aren't affected, and your consumption isn't stopped". Cost data usually arrives 8 to 24 hours late and budgets are checked every 24 hours. A new subscription can take up to 48 hours before Cost Management features work. So a forgotten virtual machine can keep using credit for a day or more before you hear about it. The fix is simple: delete what you are not using, and check the balance in the Sponsorships portal each time you finish a session.

## Common ways it goes wrong

- Signing up with a personal email instead of the school one.
- Leaving a virtual machine running over a weekend.
- Building a demo that must be up all day on a service limited to 1 hour per day.
- Forgetting the 12-month end date and losing the deployed project.
- Using the credit for a paid client project, which the terms do not allow.

## What to do with it

- **Host a small API:** put a detection model behind a simple web endpoint and call it from a script. Packing it into a container first makes this easier, see [Dockerize a Computer Vision App](post:dockerize-a-computer-vision-app).
- **Run a demo site:** a small web app that shows detections on a sample clip.
- **Store results:** keep counts and timestamps in a database, not raw video. [MongoDB Atlas for Students](post:mongodb-atlas-student-credit-for-ai-projects) is another free place for this.
- **Learn deployment:** containers, logs, keys and costs. This is the part employers ask about.

Train in a free notebook rather than paying for a GPU virtual machine from the credit. See [Training on Google Colab](post:train-on-google-colab) for how far the free tier goes. For a free place to host a static demo with no credit at all, see [Host CV Demos Free on GitHub Pages](post:host-cv-demos-free-on-github-pages). The wider pack is covered in [GitHub Student Developer Pack: What You Get](post:github-student-developer-pack-what-you-actually-get).

## Be honest in your portfolio

Write what you built, which services it used and what it cost. A line such as "deployed a people counter on Azure and tracked the monthly cost" is stronger than a list of buzzwords, as long as it is true and you can show the numbers.

*Last checked: 23 December 2026.*

Primary references: [Azure for Students](https://azure.microsoft.com/en-us/free/students), [Azure for Education FAQ](https://learn.microsoft.com/azure/education-hub/faq), [GitHub Student Developer Pack offers](https://education.github.com/pack/offers).
