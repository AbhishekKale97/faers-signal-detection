import pandas as pd
import numpy as np

def calculate_prr(df, min_reports=3, prr_threshold=2.0):
    """
    Calculate Proportional Reporting Ratio (PRR) for all drug-reaction pairs.
    
    PRR = (a / (a+b)) / (c / (c+d))
    Where:
        a = reports of drug X with reaction Y
        b = reports of drug X WITHOUT reaction Y
        c = reports of ALL OTHER drugs with reaction Y
        d = reports of ALL OTHER drugs WITHOUT reaction Y
    
    Signal criteria (standard pharmacovigilance thresholds):
        - PRR >= 2.0
        - report count (a) >= 3
    """

    print("Calculating PRR for all drug-reaction pairs...")
    print("This may take 1-2 minutes...\n")

    # Total reports per drug
    drug_totals = df.groupby('drugname')['primaryid'].nunique()

    # Total reports per reaction (across all drugs)
    reac_totals = df.groupby('pt')['primaryid'].nunique()

    # Total unique reports in entire dataset
    N = df['primaryid'].nunique()

    # Count reports for each drug-reaction pair (a)
    pair_counts = (
        df.groupby(['drugname', 'pt'])['primaryid']
        .nunique()
        .reset_index()
        .rename(columns={'primaryid': 'a'})
    )

    print(f"Total drug-reaction pairs to evaluate: {len(pair_counts):,}")

    # Merge in drug totals and reaction totals
    pair_counts['drug_total'] = pair_counts['drugname'].map(drug_totals)
    pair_counts['reac_total'] = pair_counts['pt'].map(reac_totals)

    # Calculate PRR components
    # a = drug X + reaction Y count
    # b = drug X total - a (drug X without reaction Y)
    # c = reaction Y total - a (other drugs with reaction Y)
    # d = N - drug_total - c (other drugs without reaction Y)

    pair_counts['b'] = pair_counts['drug_total'] - pair_counts['a']
    pair_counts['c'] = pair_counts['reac_total'] - pair_counts['a']
    pair_counts['d'] = N - pair_counts['drug_total'] - pair_counts['c']

    # PRR = (a/(a+b)) / (c/(c+d))
    pair_counts['prr'] = (
        (pair_counts['a'] / (pair_counts['a'] + pair_counts['b'])) /
        (pair_counts['c'] / (pair_counts['c'] + pair_counts['d']))
    )

    # Reporting Odds Ratio (ROR) — bonus metric used alongside PRR
    pair_counts['ror'] = (pair_counts['a'] * pair_counts['d']) / (pair_counts['b'] * pair_counts['c'])

    # Replace infinities (division by zero edge cases)
    pair_counts.replace([np.inf, -np.inf], np.nan, inplace=True)

    # Apply signal thresholds
    signals = pair_counts[
        (pair_counts['a'] >= min_reports) &
        (pair_counts['prr'] >= prr_threshold)
    ].copy()

    signals = signals.sort_values('prr', ascending=False)

    print(f"Total signals detected: {len(signals):,}")
    print(f"  (PRR >= {prr_threshold} and reports >= {min_reports})")

    return pair_counts, signals


if __name__ == "__main__":
    print("Loading cleaned data...")
    df = pd.read_csv('../data/cleaned_faers.csv', low_memory=False)

    # Focus on top 100 drugs for performance
    # (full run would take very long)
    top_drugs = df['drugname'].value_counts().head(100).index.tolist()
    df_filtered = df[df['drugname'].isin(top_drugs)]
    print(f"Analyzing top 100 drugs — {len(df_filtered):,} records\n")

    all_pairs, signals = calculate_prr(df_filtered)

    # Save results
    signals.to_csv('../data/signals.csv', index=False)
    print("\nSaved signals to ../data/signals.csv")

    # Preview top signals
    print("\nTop 20 strongest signals (highest PRR):")
    print(
        signals[['drugname', 'pt', 'a', 'prr', 'ror']]
        .head(20)
        .to_string(index=False)
    )

    print("\nTop signals for DUPIXENT specifically:")
    dupixent = signals[signals['drugname'] == 'DUPIXENT'].head(10)
    print(dupixent[['drugname', 'pt', 'a', 'prr']].to_string(index=False))