"""Figures for size-a-power-supply-for-an-edge-ai-device."""
import matplotlib.pyplot as plt
from style import C, ACCENT, INK2, save

SLUG = "size-a-power-supply-for-an-edge-ai-device"
# Power available at the powered device (watts), from the IEEE PoE standards.
names = ["802.3af\n(PoE)", "802.3at\n(PoE+)", "802.3bt Type 3\n(PoE++)", "802.3bt Type 4\n(PoE++)"]
watts = [12.95, 25.5, 51, 71.3]

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(names, watts, color=[C[2], C[0], C[1], C[3] if len(C) > 3 else C[0]])
for b, w in zip(bars, watts):
    ax.text(b.get_x() + b.get_width() / 2, w + 1.2, f"{w:g} W", ha="center", color=INK2, fontsize=12)
ax.set_ylabel("Power at the device (W)")
ax.set_title("Each PoE standard has a hard ceiling at the device", color=ACCENT)
ax.set_ylim(0, 82)
save(fig, f"{SLUG}-poe-budget.png")
