---
title: "GitHub Copilot Student: How to Get It Free and Set It Up"
description: "How to get GitHub Copilot free as a verified student, how to turn it on in VS Code, and how to use it for AI and computer vision code without trusting it blindly."
category: "AI Tools"
date: 2026-12-07
updated: 2026-12-08
tags: [github-copilot, github-student-pack, free-ai-tools, vs-code, students, coding-assistant]
retired: true
---

GitHub Copilot is an AI assistant inside your code editor. It suggests the next line, explains code and answers questions in a chat panel. A paid plan costs money, but the GitHub Student Developer Pack lists Copilot Student as a free benefit while you are a verified student. Allowances and models change, so read the plan page on GitHub for today's limits. *Last checked 6 December 2026.*

<figure style="max-width:315px;margin:1.5rem auto;text-align:center"><iframe width="315" height="560" src="https://www.youtube-nocookie.com/embed/gliBgTHtw0U" title="Get GitHub Copilot free as a student: step by step" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen style="border:0;max-width:100%"></iframe><figcaption>Watch: Get GitHub Copilot free as a student: step by step. <a href="https://www.youtube.com/@easiesttech6875">More on YouTube</a></figcaption></figure>

## What you need before you start

- **A GitHub account** with your real name on the profile, plus a profile photo and a short bio. Reviewers do look at these.
- **Proof that you are a student.** The easiest proof is a school email address that GitHub recognises. If you do not have one, use a document that shows your name, your school and the current dates, such as a student card or an enrolment letter.
- **A device with a camera.** The application can ask you to take a photo of your document, to show it belongs to you.
- **Location access in your browser.** If it is blocked, the application can fail.
- **Age 13 or older.** That is GitHub's minimum age, and the education programme follows it.
- **Two-factor sign-in** on your GitHub account is a good idea, because the pack gives you access to paid tools.

## Step by step

1. **Apply for the pack.** Open the official [GitHub Education page](https://education.github.com/pack) and choose the student sign-up. The full walkthrough is in [GitHub Student Developer Pack: What You Actually Get](post:github-student-developer-pack-what-you-actually-get).
2. **Verify you are a student.** Add your school email, or upload your proof. Use a sharp, well-lit photo where the name, school and dates are readable. Do not crop the edges.
3. **Wait for approval.** Many people are approved within a few days, and some need more than one try. You will get an email.
4. **Find Copilot in your settings.** Open your GitHub settings and go to the Copilot section. If you are approved, it offers the student plan. Turn it on and accept the terms.
5. **Sign in from VS Code.** Recent versions have Copilot built in, so there is no extension to install. Sign in with the same GitHub account. The official [VS Code setup guide](https://code.visualstudio.com/docs/copilot/setup) shows each screen.
6. **Test it.** Open a file, type a comment such as "function that counts people in a list of detections", and see if a grey suggestion appears.

## If something goes wrong

- **The Copilot student option is missing.** Approval may still be processing. Check that your Pro status shows as active, then wait a few days and try again.
- **Your application was rejected.** Read the reason. Common causes are a blurry document, a name that does not match your GitHub profile, a school email that is not recognised, or a blocked location. Fix one thing and apply again.
- **Sign-in in VS Code fails.** Make sure you use the same GitHub account that holds the student plan, and sign out and in again.
- **It worked and then stopped.** Student access ends when you are no longer verified, so renew when your verification expires, while you still study.

Plan prices and allowances change, so read the Copilot plan page on GitHub for the current limits. Copilot also has decision models that return probabilities; see [GitHub Copilot decision models](post:github-copilot-decision-models).

## Three ways to use it

- **Completions:** start typing a function name or a comment and accept the grey suggestion with Tab.
- **Chat:** ask "what does this error mean?" or "explain this function" with the file open.
- **Agent mode:** ask for a change across several files, then review the diff before you accept it.

## Use it well for computer vision

Good jobs for Copilot:
- Writing a data loader or a script that converts annotation formats. See [YOLO Dataset Format Explained](post:yolo-dataset-format-explained).
- Drawing boxes and labels on frames with OpenCV.
- Writing tests for your counting logic.
- Explaining someone else's repo.

Poor jobs: choosing thresholds, judging whether your results are good, or anything where a wrong answer looks right. Always run the code on real clips and check the numbers by hand.

## Habits that keep you safe

- Read every suggestion. It can invent function names that do not exist.
- Do not paste API keys, customer data or private footage into chat.
- Check licences if it produces a long block that looks copied. Copilot has settings for suggestions that match public code.
- Keep learning the basics. If you cannot explain the code, you cannot fix it.

## If you lose access

Student access ends when you are no longer verified. Renew your student status when it expires, and keep a free alternative ready, such as the free tiers in [Free LLM APIs for Developers](post:free-llm-apis-for-developers-and-their-limits).
