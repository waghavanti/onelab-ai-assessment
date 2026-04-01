import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Payment Reconciliation", layout="wide")

st.title("💳 Payment Reconciliation Dashboard")
st.write("This app simulates platform transactions and bank settlements, then finds reconciliation mismatches.")

# -----------------------------
# STEP 1: CREATE PLATFORM TRANSACTIONS
# -----------------------------
def generate_transactions():
    transactions = [
        {"transaction_id": "TXN1001", "amount": 500.00, "transaction_date": "2024-03-28", "type": "payment"},
        {"transaction_id": "TXN1002", "amount": 1200.00, "transaction_date": "2024-03-29", "type": "payment"},
        {"transaction_id": "TXN1003", "amount": 999.99, "transaction_date": "2024-03-30", "type": "payment"},
        {"transaction_id": "TXN1004", "amount": 100.005, "transaction_date": "2024-03-30", "type": "payment"},  # rounding issue
        {"transaction_id": "TXN1005", "amount": 1500.00, "transaction_date": "2024-03-31", "type": "payment"},  # settles next month
        {"transaction_id": "TXN1006", "amount": 750.00, "transaction_date": "2024-03-31", "type": "payment"},
        {"transaction_id": "REF2001", "amount": -300.00, "transaction_date": "2024-03-31", "type": "refund"}  # refund without original
    ]
    return pd.DataFrame(transactions)

# -----------------------------
# STEP 2: CREATE BANK SETTLEMENTS
# -----------------------------
def generate_settlements():
    settlements = [
        {"transaction_id": "TXN1001", "settlement_amount": 500.00, "settlement_date": "2024-03-29"},
        {"transaction_id": "TXN1002", "settlement_amount": 1200.00, "settlement_date": "2024-03-30"},
        {"transaction_id": "TXN1003", "settlement_amount": 999.99, "settlement_date": "2024-03-31"},
        {"transaction_id": "TXN1004", "settlement_amount": 100.00, "settlement_date": "2024-03-31"},  # rounding issue
        {"transaction_id": "TXN1005", "settlement_amount": 1500.00, "settlement_date": "2024-04-01"},  # next month settlement
        {"transaction_id": "TXN1006", "settlement_amount": 750.00, "settlement_date": "2024-03-31"},
        {"transaction_id": "TXN1006", "settlement_amount": 750.00, "settlement_date": "2024-03-31"}   # duplicate entry
    ]
    return pd.DataFrame(settlements)

# -----------------------------
# STEP 3: RECONCILIATION LOGIC
# -----------------------------
def reconcile(transactions_df, settlements_df):
    mismatches = []
    matched_count = 0

    # Find duplicate settlements
    duplicate_ids = settlements_df[settlements_df.duplicated(subset=["transaction_id"], keep=False)]["transaction_id"].unique()

    for _, txn in transactions_df.iterrows():
        txn_id = txn["transaction_id"]
        txn_amount = txn["amount"]
        txn_date = txn["transaction_date"]
        txn_type = txn["type"]

        matching_settlement = settlements_df[settlements_df["transaction_id"] == txn_id]

        # Refund without original transaction
        if txn_type == "refund" and txn_id.startswith("REF"):
            mismatches.append({
                "transaction_id": txn_id,
                "issue_type": "Refund Without Original",
                "details": "Refund exists but no original transaction found"
            })
            continue

        # Missing settlement
        if matching_settlement.empty:
            mismatches.append({
                "transaction_id": txn_id,
                "issue_type": "Missing Settlement",
                "details": "No matching bank settlement found"
            })
            continue

        # Duplicate entry
        if txn_id in duplicate_ids:
            mismatches.append({
                "transaction_id": txn_id,
                "issue_type": "Duplicate Settlement",
                "details": "Same transaction appears multiple times in bank data"
            })

        # Take first matching settlement for further checks
        settlement = matching_settlement.iloc[0]
        settle_amount = settlement["settlement_amount"]
        settle_date = settlement["settlement_date"]

        txn_month = pd.to_datetime(txn_date).month
        settle_month = pd.to_datetime(settle_date).month

        # Settled next month
        if settle_month != txn_month:
            mismatches.append({
                "transaction_id": txn_id,
                "issue_type": "Settled Next Month",
                "details": f"Transaction date: {txn_date}, Settlement date: {settle_date}"
            })

        # Rounding difference
        # Rounding difference
        # Rounding difference
        if abs(txn_amount - settle_amount) > 0 and abs(txn_amount - settle_amount) < 1:
            mismatches.append({
                "transaction_id": txn_id,
                "issue_type": "Rounding Difference",
                "details": f"Platform amount: {txn_amount}, Bank amount: {settle_amount}"
            })
        else:
            matched_count += 1

    mismatch_df = pd.DataFrame(mismatches)
    return mismatch_df, matched_count

# -----------------------------
# STEP 4: GENERATE DATA
# -----------------------------
transactions_df = generate_transactions()
settlements_df = generate_settlements()

# -----------------------------
# STEP 5: SHOW DATA TABLES
# -----------------------------
st.subheader("📄 Platform Transactions")
st.dataframe(transactions_df, use_container_width=True)

st.subheader("🏦 Bank Settlements")
st.dataframe(settlements_df, use_container_width=True)

# -----------------------------
# STEP 6: RUN RECONCILIATION
# -----------------------------
if st.button("Run Reconciliation"):
    mismatch_df, matched_count = reconcile(transactions_df, settlements_df)

    st.subheader("📊 Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Transactions", len(transactions_df))
    col2.metric("Total Settlements", len(settlements_df))
    col3.metric("Matched Records", matched_count)
    col4.metric("Mismatches Found", len(mismatch_df))

    st.subheader("⚠️ Mismatch Report")
    if not mismatch_df.empty:
        st.dataframe(mismatch_df, use_container_width=True)
    else:
        st.success("No mismatches found!")

    # Totals check for rounding issue visibility
    st.subheader("💰 Total Amount Comparison")
    total_txn = transactions_df["amount"].sum()
    total_settle = settlements_df["settlement_amount"].sum()

    totals_df = pd.DataFrame({
        "Dataset": ["Platform Transactions", "Bank Settlements"],
        "Total Amount": [total_txn, total_settle]
    })

    st.dataframe(totals_df, use_container_width=True)

    if round(total_txn, 2) != round(total_settle, 2):
        st.warning("⚠️ Total amounts do not match. This may be due to duplicates, rounding differences, or missing/extra records.")