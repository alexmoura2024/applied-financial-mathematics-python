import matplotlib.pyplot as plt

flows = [(0, -8000), (1, 9600)]
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.axhline(0, color="black")
scale = max(abs(v) for _, v in flows)
for t, amount in flows:
    y = amount / scale
    ax.annotate("", xy=(t, y), xytext=(t, 0),
                arrowprops=dict(arrowstyle="-|>", lw=2))
    number = f"{abs(amount):,.2f}"
    sign = "+ " if amount > 0 else "- " if amount < 0 else ""
    ax.text(t, y + (0.09 if amount > 0 else -0.15),
            f"{sign}$ {number}", ha="center")
ax.set_xticks([t for t, _ in flows]); ax.set_yticks([])
ax.set_ylim(-1.45, 1.45); ax.set_xlabel("Periods")
ax.set_title("Investor's cash flow")
plt.savefig("cash_flow_ch01.png", dpi=180, bbox_inches="tight")
plt.show()
