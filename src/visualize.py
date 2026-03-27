import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import numpy as np
import os

# Create outputs folder if it doesn't exist
os.makedirs('../outputs', exist_ok=True)

# Global style
plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'axes.spines.top': False,
    'axes.spines.right': False,
    'figure.dpi': 150
})

def plot_1_top_signals_bar(signals):
    """
    Chart 1: Top 20 drug-reaction signals by PRR (bar chart)
    """
    top = signals[signals['a'] >= 10].nlargest(20, 'prr').copy()
    top['label'] = top['drugname'] + '\n→ ' + top['pt']

    fig, ax = plt.subplots(figsize=(12, 9))
    bars = ax.barh(
        top['label'],
        top['prr'],
        color=sns.color_palette('Reds_r', len(top))
    )

    ax.axvline(x=2, color='gray', linestyle='--', linewidth=1, label='PRR Threshold (2.0)')
    ax.set_xlabel('Proportional Reporting Ratio (PRR)', fontsize=12)
    ax.set_title('Top 20 Adverse Drug Event Signals\n(FDA FAERS 2025 Q4)', fontsize=14, fontweight='bold')
    ax.invert_yaxis()
    ax.legend(fontsize=10)

    for bar, val in zip(bars, top['prr']):
        ax.text(bar.get_width() + 20, bar.get_y() + bar.get_height()/2,
                f'{val:.0f}', va='center', fontsize=8)

    plt.tight_layout()
    plt.savefig('../outputs/chart1_top_signals.png')
    plt.close()
    print("Saved chart1_top_signals.png")


def plot_2_dupixent_signals(signals):
    """
    Chart 2: DUPIXENT top signals — deep dive on one drug
    """
    dup = signals[signals['drugname'] == 'DUPIXENT'].nlargest(15, 'prr')

    fig, ax = plt.subplots(figsize=(11, 7))
    colors = sns.color_palette('Blues_r', len(dup))
    bars = ax.barh(dup['pt'], dup['prr'], color=colors)

    ax.axvline(x=2, color='gray', linestyle='--', linewidth=1, label='PRR Threshold (2.0)')
    ax.set_xlabel('PRR Score', fontsize=12)
    ax.set_title('DUPIXENT — Top Adverse Event Signals\n(FDA FAERS 2025 Q4)', fontsize=14, fontweight='bold')
    ax.invert_yaxis()
    ax.legend()

    for bar, (_, row) in zip(bars, dup.iterrows()):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                f"PRR: {row['prr']:.1f}  (n={int(row['a'])})",
                va='center', fontsize=8.5)

    plt.tight_layout()
    plt.savefig('../outputs/chart2_dupixent_signals.png')
    plt.close()
    print("Saved chart2_dupixent_signals.png")


def plot_3_signal_heatmap(signals):
    """
    Chart 3: Heatmap — top 15 drugs vs top 15 reactions
    """
    top_drugs = signals.groupby('drugname')['a'].sum().nlargest(15).index.tolist()
    top_reacs = signals.groupby('pt')['a'].sum().nlargest(15).index.tolist()

    filtered = signals[
        signals['drugname'].isin(top_drugs) &
        signals['pt'].isin(top_reacs)
    ]

    pivot = filtered.pivot_table(
        index='drugname',
        columns='pt',
        values='prr',
        aggfunc='max'
    ).fillna(0)

    fig, ax = plt.subplots(figsize=(16, 8))
    sns.heatmap(
        pivot,
        cmap='YlOrRd',
        linewidths=0.5,
        annot=False,
        ax=ax,
        cbar_kws={'label': 'PRR Score'}
    )

    ax.set_title('Drug-Reaction Signal Heatmap\n(Top 15 Drugs × Top 15 Reactions)', 
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('Adverse Reaction', fontsize=11)
    ax.set_ylabel('Drug', fontsize=11)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.yticks(rotation=0, fontsize=8)

    plt.tight_layout()
    plt.savefig('../outputs/chart3_heatmap.png')
    plt.close()
    print("Saved chart3_heatmap.png")


def plot_4_report_volume(df_clean):
    """
    Chart 4: Report volume by top 15 drugs (shows data scale)
    """
    top = df_clean['drugname'].value_counts().head(15)

    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.bar(
        range(len(top)),
        top.values,
        color=sns.color_palette('viridis', len(top))
    )
    ax.set_xticks(range(len(top)))
    ax.set_xticklabels(top.index, rotation=40, ha='right', fontsize=9)
    ax.set_ylabel('Number of Reports', fontsize=12)
    ax.set_title('Report Volume — Top 15 Most Reported Drugs\n(FDA FAERS 2025 Q4)', 
                 fontsize=14, fontweight='bold')

    for bar, val in zip(bars, top.values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
                f'{val:,}', ha='center', fontsize=8)

    plt.tight_layout()
    plt.savefig('../outputs/chart4_report_volume.png')
    plt.close()
    print("Saved chart4_report_volume.png")


def plot_5_prr_vs_reports(signals):
    """
    Chart 5: PRR vs Report Count scatter — shows signal strength vs evidence base
    """
    plot_data = signals[
        (signals['a'] >= 5) &
        (signals['prr'] <= 500)
    ].copy()

    fig, ax = plt.subplots(figsize=(11, 7))

    scatter = ax.scatter(
        plot_data['a'],
        plot_data['prr'],
        alpha=0.4,
        c=plot_data['prr'],
        cmap='YlOrRd',
        s=15
    )

    # Highlight DUPIXENT signals
    dup = signals[signals['drugname'] == 'DUPIXENT']
    ax.scatter(dup['a'], dup['prr'], color='blue', s=40, label='DUPIXENT', zorder=5)

    ax.axhline(y=2, color='gray', linestyle='--', linewidth=1, label='PRR Threshold')
    ax.set_xscale('log')
    ax.set_xlabel('Number of Reports (log scale)', fontsize=12)
    ax.set_ylabel('PRR Score', fontsize=12)
    ax.set_title('Signal Strength vs Evidence Base\n(PRR vs Report Count)', 
                 fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)

    plt.colorbar(scatter, ax=ax, label='PRR Score')
    plt.tight_layout()
    plt.savefig('../outputs/chart5_prr_vs_reports.png')
    plt.close()
    print("Saved chart5_prr_vs_reports.png")


if __name__ == "__main__":
    print("Loading data...")
    signals = pd.read_csv('../data/signals.csv')
    df_clean = pd.read_csv('../data/cleaned_faers.csv', low_memory=False)

    print("Generating charts...\n")
    plot_1_top_signals_bar(signals)
    plot_2_dupixent_signals(signals)
    plot_3_signal_heatmap(signals)
    plot_4_report_volume(df_clean)
    plot_5_prr_vs_reports(signals)

    print("\nAll 5 charts saved to ../outputs/")