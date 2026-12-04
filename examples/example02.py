def fv(principal, rate, periods):
    return principal * (1 + rate)**periods

rate = 0.12  # decimal rate = 12 percent
print(f"FV: $ {fv(10000, rate, 1):,.2f}")
print(f"Rate: {rate:.1%}")
# % between numbers is the remainder operator.
# For a percentage axis, use 100 * rates.
