from typing import Optional

from pydantic import BaseModel, Field, ValidationError

#---------------------------------------------------------------------
# 1) Create a pydantic class for amazon product listing
#
# product_id : int
# amount : int
# quantity : int
# review_count : int (1-5) #optional
# description : str
#---------------------------------------------------------------------


class AmazonProduct(BaseModel):
    product_id: int = Field(gt=0)                          # must be positive
    amount: int = Field(gt=0)                              # price must be positive
    quantity: int = Field(gt=0)                            # at least 1 unit
    review_count: Optional[int] = Field(default=None, ge=1, le=5)  # optional, 1-5
    description: str = Field(min_length=1)                 # can't be empty


#---------------------------------------------------------------------
# 2) Test for good data and bad data(negative, zero, optional works)
#---------------------------------------------------------------------

good_data = [
    {"product_id": 1, "amount": 499, "quantity": 10, "review_count": 4, "description": "Wireless mouse"},
    {"product_id": 2, "amount": 1299, "quantity": 1, "description": "Keyboard (no review_count)"},  # optional field left out
    {"product_id": 3, "amount": 99, "quantity": 5, "review_count": None, "description": "USB cable"},  # optional set to None
    {"product_id": 4, "amount": 50, "quantity": 2, "review_count": 1, "description": "Lower edge of review range"},
    {"product_id": 5, "amount": 50, "quantity": 2, "review_count": 5, "description": "Upper edge of review range"},
]

bad_data = [
    {"product_id": -1, "amount": 499, "quantity": 10, "description": "Negative product_id"},
    {"product_id": 0, "amount": 499, "quantity": 10, "description": "Zero product_id"},
    {"product_id": 6, "amount": -100, "quantity": 10, "description": "Negative amount"},
    {"product_id": 7, "amount": 0, "quantity": 10, "description": "Zero amount"},
    {"product_id": 8, "amount": 499, "quantity": -3, "description": "Negative quantity"},
    {"product_id": 9, "amount": 499, "quantity": 0, "description": "Zero quantity"},
    {"product_id": 10, "amount": 499, "quantity": 1, "review_count": 0, "description": "review_count below 1"},
    {"product_id": 11, "amount": 499, "quantity": 1, "review_count": 6, "description": "review_count above 5"},
    {"product_id": 12, "amount": 499, "quantity": 1, "description": ""},  # empty description
    {"product_id": 13, "amount": "abc", "quantity": 1, "description": "Non-numeric amount"},
    {"product_id": 14, "quantity": 1, "description": "Missing amount"},
]


print("=== GOOD DATA (should all pass) ===")
for item in good_data:
    try:
        product = AmazonProduct(**item)
        print("PASS:", product)
    except ValidationError as e:
        print("UNEXPECTED FAIL:", item, "\n", e)

print("\n=== BAD DATA (should all fail) ===")
for item in bad_data:
    try:
        product = AmazonProduct(**item)
        print("UNEXPECTED PASS:", product)
    except ValidationError as e:
        err = e.errors()[0]
        print(f"FAIL (expected): {item.get('description') or item} -> {err['loc'][0]}: {err['msg']}")
