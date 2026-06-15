import pandas as pd
import os
import sys


# ─────────────────────────────────────────────
# HELPER: load and clean a single CSV file
# ─────────────────────────────────────────────
def load_and_clean(filepath):
    """Read a CSV file, clean column names and email values."""

    # Check that the file actually exists on disk
    if not os.path.exists(filepath):
        print(f"[ERROR] File not found: {filepath}")
        sys.exit(1)

    # Load the file into a pandas DataFrame
    df = pd.read_csv(filepath)

    # Abort early if the file has no rows
    if df.empty:
        print(f"[ERROR] The file is empty: {filepath}")
        sys.exit(1)

    # Strip leading/trailing spaces from column names, then lowercase them
    df.columns = df.columns.str.strip().str.lower()

    # Make sure an 'email' column is present after cleaning
    if "email" not in df.columns:
        print(f"[ERROR] No 'email' column found in: {filepath}")
        print(f"        Columns detected: {list(df.columns)}")
        sys.exit(1)

    # Clean the email values: strip spaces and convert to lowercase
    df["email"] = df["email"].astype(str).str.strip().str.lower()

    return df


# ─────────────────────────────────────────────
# MAIN comparison logic
# ─────────────────────────────────────────────
def compare_files(registered_path, participants_path):

    print("\n====================================================")
    print("  CSV Comparison Tool")
    print("====================================================\n")

    # ── Step 1: Load both CSV files ──────────────────────────
    print(f"Loading '{registered_path}' ...")
    registered = load_and_clean(registered_path)

    print(f"Loading '{participants_path}' ...")
    participants = load_and_clean(participants_path)

    # ── Step 2: Build sets of emails for fast lookup ─────────
    registered_emails   = set(registered["email"])
    participants_emails = set(participants["email"])

    # ── Step 3: Compute the three groups ────────────────────

    # Group 1 – registered AND attended (intersection)
    both_emails = registered_emails & participants_emails

    # Group 2 – registered but did NOT attend (in registered, not in participants)
    reg_not_att_emails = registered_emails - participants_emails

    # Group 3 – attended but were NOT registered (in participants, not in registered)
    att_not_reg_emails = participants_emails - registered_emails

    # ── Step 4: Filter the original DataFrames by those email sets ──

    attended_registered     = registered[registered["email"].isin(both_emails)]
    registered_not_attended = registered[registered["email"].isin(reg_not_att_emails)]
    attended_not_registered = participants[participants["email"].isin(att_not_reg_emails)]

    # ── Step 5: Save the three output files ─────────────────
    attended_registered.to_csv("attended_registered.csv", index=False)
    print("Saved -> attended_registered.csv")

    registered_not_attended.to_csv("registered_not_attended.csv", index=False)
    print("Saved -> registered_not_attended.csv")

    attended_not_registered.to_csv("attended_not_registered.csv", index=False)
    print("Saved -> attended_not_registered.csv")

    # ── Step 6: Print the summary ────────────────────────────
    print("\n====================================================")
    print("  SUMMARY")
    print("====================================================")
    print(f"  Total registered                  : {len(registered)}")
    print(f"  Total participants (attended)      : {len(participants)}")
    print(f"  Registered AND attended            : {len(attended_registered)}")
    print(f"  Registered but did NOT attend      : {len(registered_not_attended)}")
    print(f"  Attended but were NOT registered   : {len(attended_not_registered)}")
    print("====================================================\n")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    compare_files("registered.csv", "participants.csv")
