import pandas as pd

def load_faers_data(data_path):
    """
    Load and merge FAERS quarterly files into one combined DataFrame.
    Returns a merged drug-reaction DataFrame.
    """

    print("Loading DRUG file...")
    drug = pd.read_csv(
        f'{data_path}/DRUG25Q4.txt',
        delimiter='$',
        encoding='utf-8',
        low_memory=False,         # fixes the DtypeWarning
        usecols=['primaryid', 'drugname', 'role_cod']  # only columns we need
    )

    print("Loading REAC file...")
    reac = pd.read_csv(
        f'{data_path}/REAC25Q4.txt',
        delimiter='$',
        encoding='utf-8',
        low_memory=False,
        usecols=['primaryid', 'pt']   # pt = preferred term (reaction name)
    )

    print("Loading DEMO file...")
    demo = pd.read_csv(
        f'{data_path}/DEMO25Q4.txt',
        delimiter='$',
        encoding='utf-8',
        low_memory=False,
        usecols=['primaryid', 'age', 'sex', 'reporter_country']
    )

    # Keep only PRIMARY SUSPECT drugs (role_cod == 'PS')
    # These are drugs most likely responsible for the reaction
    print("Filtering primary suspect drugs...")
    drug_ps = drug[drug['role_cod'] == 'PS'].copy()

    # Merge drug + reaction on primaryid
    print("Merging DRUG + REAC...")
    drug_reac = pd.merge(drug_ps, reac, on='primaryid', how='inner')

    # Merge with demographics
    print("Merging with DEMO...")
    combined = pd.merge(drug_reac, demo, on='primaryid', how='left')

    print(f"\nDone! Combined shape: {combined.shape}")
    print(f"Unique drugs: {combined['drugname'].nunique()}")
    print(f"Unique reactions: {combined['pt'].nunique()}")

    return combined


if __name__ == "__main__":
    df = load_faers_data('../data')
    print("\nSample rows:")
    print(df.head())
    df.to_csv('../data/combined_faers.csv', index=False)
    print("\nSaved to ../data/combined_faers.csv")