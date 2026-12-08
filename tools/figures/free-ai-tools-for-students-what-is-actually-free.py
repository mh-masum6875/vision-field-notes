"""Status board of the offers described in the post, as checked on 6 December 2026."""
from style import C, INK2, GOOD, CRIT, WARN, save
from boxes import canvas, box

fig, ax = canvas(80, 40)
cols = [("Available", GOOD, [("GitHub Copilot", "free if verified"), ("Google AI Pro", "eligibility varies"),
                             ("Perplexity", "student price")]),
        ("Ended or none", CRIT, [("ChatGPT Plus offer", "reported closed"), ("Claude", "no personal\nstudent plan")]),
        ("Free for everyone", C[0], [("ChatGPT, Claude,", "Gemini, Perplexity"), ("Google AI Studio", "daily limits apply")])]
for i, (head, color, items) in enumerate(cols):
    x = 1 + i * 26.5
    ax.text(x + 12, 37, head, ha="center", fontsize=12, weight="bold", color=color)
    for j, (t, s) in enumerate(items):
        box(ax, x, 25 - j * 10.5, 24, 9, t, s, color=color, size=10.5)
ax.text(1, 0.8, "Checked 6 December 2026. Open the official page before relying on any offer.", fontsize=9, color=INK2)
save(fig, "free-ai-tools-students-status.png")
