import pandas as pd

def clean_faers(df):
    """
    Clean the combined FAERS DataFrame.
    Steps:
        1. Standardize drug names (uppercase, strip whitespace)
        2. Standardize reaction names
        3. Remove nulls in critical columns
        4. Remove duplicates (same report, same drug, same reaction)
        5. Basic age filtering (remove impossible ages)
    """

    print(f"Starting shape: {df.shape}")

    # --- Step 1: Standardize drug names ---
    # Uppercase + strip whitespace fixes 80% of name inconsistency
    df['drugname'] = df['drugname'].str.upper().str.strip()

    # --- Step 2: Standardize reaction names ---
    df['pt'] = df['pt'].str.upper().str.strip()

    # --- Step 3: Drop rows where drug or reaction is missing ---
    before = len(df)
    df = df.dropna(subset=['drugname', 'pt'])
    print(f"Dropped {before - len(df)} rows with missing drug/reaction")

    # --- Step 4: Remove exact duplicates ---
    # Same report ID + same drug + same reaction = duplicate entry
    before = len(df)
    df = df.drop_duplicates(subset=['primaryid', 'drugname', 'pt'])
    print(f"Dropped {before - len(df)} duplicate drug-reaction pairs")

    # --- Step 5: Filter impossible ages ---
    # Keep only ages between 0 and 120
    before = len(df)
    df = df[df['age'].isna() | df['age'].between(0, 120)]
    print(f"Dropped {before - len(df)} rows with impossible ages")

    # --- Step 6: Standardize sex column ---
    df['sex'] = df['sex'].str.upper().str.strip()
    df['sex'] = df['sex'].map({'M': 'Male', 'F': 'Female', 'UNK': 'Unknown'})
    df['sex'] = df['sex'].fillna('Unknown')

    print(f"\nFinal shape: {df.shape}")
    print(f"Unique drugs after cleaning: {df['drugname'].nunique()}")
    print(f"Unique reactions after cleaning: {df['pt'].nunique()}")

    return df


def get_top_drugs(df, n=50):
    """Return top N most reported drugs — we'll focus PRR on these."""
    return df['drugname'].value_counts().head(n).index.tolist()


def get_top_reactions(df, n=100):
    """Return top N most reported reactions."""
    return df['pt'].value_counts().head(n).index.tolist()


if __name__ == "__main__":
    print("Loading combined data...")
    df = pd.read_csv('../data/combined_faers.csv', low_memory=False)

    df_clean = clean_faers(df)

    # Save cleaned data
    df_clean.to_csv('../data/cleaned_faers.csv', index=False)
    print("\nSaved to ../data/cleaned_faers.csv")

    # Preview top drugs and reactions
    print("\nTop 10 most reported drugs:")
    print(df_clean['drugname'].value_counts().head(10))

    print("\nTop 10 most reported reactions:")
    print(df_clean['pt'].value_counts().head(10))