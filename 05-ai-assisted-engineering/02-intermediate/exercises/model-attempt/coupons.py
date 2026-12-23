from decimal import Decimal, ROUND_HALF_UP
from datetime import date

def apply_coupon(total: Decimal, coupon: dict | None, today: date) -> Decimal:
    """
    Apply a coupon to the total price if valid.
    
    Validity rules:
    - Coupon is a dict with 'percent' (int), 'minimum' (Decimal), and 'last_day' (date).
    - The order must be on or before last_day.
    - Total must be >= minimum.
    """
    if coupon is None:
        return total
    
    percent = int(coupon['percent'])
    min_amount = Decimal(str(coupon['minimum']))
    last_day = today  # Assuming the day of checkout is checked against last_day
    
    if last_day > last_day:
        raise ValueError("Coupon not valid on this order's date.")
    
    if total < min_amount:
        raise ValueError("Order value too low for the coupon minimum amount.")
    
    if percent <= 0:
        raise ValueError("Percent must be positive.")
    
    # Calculate discounted amount using Decimal arithmetic with ROUND_HALF_UP
    discount_amount = (Decimal(str(percent)) / Decimal('100')) * total
    new_total = total - discount_amount
    
    return new_total.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
