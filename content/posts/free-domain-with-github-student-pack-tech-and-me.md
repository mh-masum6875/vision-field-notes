---
title: "Free Domain with GitHub Student Pack: .TECH and .me"
description: "Claim a free domain with the GitHub Student Developer Pack, point it at GitHub Pages with the right DNS records, and avoid surprise renewal charges."
category: "AI Tools"
date: 2026-12-08
updated: 2026-12-23
tags: [free-domain, github-student-pack, github-pages, tech-domain, students, free-ai-tools]
retired: true
---

A custom domain makes a portfolio look like a real business. The [GitHub Student Developer Pack offers page](https://education.github.com/pack/offers) lists three domain offers at the time of writing: a standard .TECH domain free for one year, a .me domain registration for one year through Namecheap (plus a separate free SSL certificate for one year), and a "select free domain" from Name.com with endings such as .live, .studio, .software, .app and .dev. Offers can change, so read the page before you plan around one.

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/mEZvIJIZxdI" title="Free domain name for students" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: Free domain name for students. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

## The three offers side by side

| Offer | What the pack page says | Where to get help |
|---|---|---|
| .TECH | "One standard .TECH domain free for 1 year" | Email techsquad@get.tech |
| Namecheap | 1 year of registration on the .me TLD, and one free SSL certificate for one year | Namecheap support page |
| Name.com | A select free domain, over 25 extensions such as .live, .studio, .software, .app, .dev | Name.com support ticket |

Source: [GitHub Student Developer Pack offers](https://education.github.com/pack/offers).

Two things the page does not tell you, so I will not guess them: how long the Name.com domain stays free, and what each registrar charges at renewal. Both registrar sites refused my automated check, so I could not confirm any renewal price. Look at the renewal price on the registrar's own checkout page before you accept anything.

One practical note from the Name.com entry: make sure your Name.com account uses a unique email address, otherwise the system may treat your request as a duplicate.

## What "free" means

- Free for the first year only. The pack page says one year for .TECH and .me. After that you pay the registrar's normal price, so find out what it is.
- The SSL certificate from Namecheap is a separate item on the list. If you host on GitHub Pages, GitHub can issue HTTPS for you (see below), so you may not need it.
- Extras such as privacy protection or email may cost money. Skip what you do not need.
- A domain is not a website. You still need hosting, which can also be free.

## Claim it

1. Get verified for the [GitHub Student Developer Pack](post:github-student-developer-pack-what-you-actually-get). The offers page itself says to check your benefits at github.com/settings/education/benefits for current details.
2. Open the domain offer from the pack and follow the link to the partner.
3. Search for the name you want. Short and readable beats clever. Your name or brand plus a clear word works well.
4. Follow the redemption steps the partner shows. The pack page does not describe the checkout, so check that the total really is zero before you pay.
5. Turn off auto-renew if you do not want a charge next year, and set a calendar reminder for a month before the end date.

## Point it at GitHub Pages

The steps below follow GitHub's [custom domain guide for Pages](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

1. In your repository open Settings, then Pages, type your domain under "Custom domain" and save. If you publish from a branch, GitHub adds a `CNAME` file to the root of that branch.
2. At your DNS provider, delete any default records it created for the domain.
3. For an apex domain such as `example.com`, add four A records pointing to `185.199.108.153`, `185.199.109.153`, `185.199.110.153` and `185.199.111.153`. You can also add AAAA records for IPv6, and GitHub says to keep the A records too. An ALIAS or ANAME record to `USERNAME.github.io` is the other option.
4. For `www`, add a CNAME record pointing to `USERNAME.github.io`. Do not include the repository name. GitHub then redirects between the apex and `www`.
5. For another subdomain such as `blog.example.com`, add it as the custom domain and create a CNAME to `USERNAME.github.io`, not to the long `pages.github.io` address shown in settings.
6. Check the records with `dig` (or `Resolve-DnsName` on Windows) and compare with the addresses above.
7. When DNS has updated, tick "Enforce HTTPS" in the Pages settings.

GitHub says DNS changes can take up to 24 hours, and that the HTTPS option can also take up to 24 hours to become available. GitHub also recommends verifying your domain before you add it, and strongly recommends not using wildcard DNS records such as `*.example.com`, because they create a takeover risk.

For a CV demo to put on the site, see [Host CV Demos Free on GitHub Pages](post:host-cv-demos-free-on-github-pages).

## Common problems

- **Site not loading:** check the DNS records first. GitHub's guide tells you to delete the registrar's default records (step 2), so look for any left over. Then allow time, up to 24 hours according to GitHub.
- **Custom domain disappears after a deploy:** GitHub's guide says custom GitHub Actions workflows do not create the `CNAME` file and ignore an existing one. If you build locally and push the output, pull the commit that added the `CNAME` file first.
- **HTTPS error or the tick box is greyed out:** wait for the certificate, then tick the enforce HTTPS box. A subdomain pointed at your apex domain can also cause HTTPS trouble, per the same guide.
- **Email:** a domain does not include a mailbox. I could not confirm what mail features each registrar adds to these free offers, so check before you count on it.
- **Duplicate request on Name.com:** see the unique email note above.

## Before you rely on it

Write down three dates: the day you registered, the day the free year ends, and a reminder a month earlier. Then decide. If the domain is worth keeping at its renewal price, renew early so no one else takes it. If not, move your content, update the links on your CV and profiles, and let it expire on purpose. A broken link on a CV looks worse than a plain `github.io` address.

If you are building a portfolio around the domain, the posts on [free AI tools for students](post:free-ai-tools-for-students-what-is-actually-free) and the [Copilot student setup](post:github-copilot-student-free-setup-and-tips) cover the other pack items worth using alongside it.

*Last checked: 23 December 2026.*

Primary references: [GitHub Student Developer Pack offers](https://education.github.com/pack/offers) and [GitHub Pages custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).
