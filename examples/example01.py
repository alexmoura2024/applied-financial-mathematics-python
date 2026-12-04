rate = 0.12  # effective annual rate
receipt = 11500.0
pv_future = receipt / (1 + rate)
pv_today = 10000.0
advantage = pv_future - pv_today
print(f"Present value: $ {pv_future:,.2f}")
print(f"Advantage: $ {advantage:,.2f}")
