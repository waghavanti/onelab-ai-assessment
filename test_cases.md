\# Test Cases



\## Test Case 1: Normal Match



Input: Same transaction exists in both platform and bank data

Expected Output: Marked as matched



\## Test Case 2: Settlement in Next Month



Input: Transaction date is March 31, settlement date is April 1

Expected Output: Flagged as "Settled Next Month"



\## Test Case 3: Rounding Difference



Input: Platform amount = 100.005, Bank amount = 100.00

Expected Output: Flagged as "Rounding Difference"



\## Test Case 4: Duplicate Settlement



Input: Same transaction ID appears twice in bank data

Expected Output: Flagged as "Duplicate Entry"



\## Test Case 5: Refund Without Original



Input: Refund record exists but original transaction not found

Expected Output: Flagged as "Refund Without Original"



