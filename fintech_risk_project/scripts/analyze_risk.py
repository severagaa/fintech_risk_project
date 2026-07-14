import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Konfigurasi visualisasi premium
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 16,
    'figure.dpi': 150
})

PRIMARY_COLOR = "#1f77b4"  # Biru untuk Paid / Normal
DEFAULT_COLOR = "#d62728"  # Merah untuk Default / NPL

def calculate_npl_rate(df):
    total = len(df)
    if total == 0:
        return 0.0
    defaults = len(df[df['LoanStatus'] == 'Default'])
    return (defaults / total) * 100

def run_npl_segment_analysis(df_risk, output_dir):
    print("--- 1. Analisis NPL (Tingkat Wanprestasi) Per Segmen ---")
    
    # Hitung NPL Keseluruhan
    overall_npl = calculate_npl_rate(df_risk)
    print(f"Total Aplikasi: {len(df_risk)}")
    print(f"Rasio NPL Keseluruhan (TWP90): {overall_npl:.2f}%\n")
    
    # Buat kategori untuk Income
    df_risk['IncomeRange'] = pd.cut(
        df_risk['MonthlyIncome'], 
        bins=[0, 5000000, 10000000, 100000000],
        labels=['< Rp 5 Juta (UMR)', 'Rp 5 Juta - Rp 10 Juta', '> Rp 10 Juta']
    )
    
    # Kategori untuk DTI
    df_risk['DTIRange'] = pd.cut(
        df_risk['DTI_Ratio'],
        bins=[0, 0.20, 0.40, 1.0],
        labels=['Rendah (<20%)', 'Sedang (20-40%)', 'Tinggi (>40%)']
    )
    
    # 1. Grafik NPL Rate per Segmen Pendapatan & DTI
    npl_income = df_risk.groupby('IncomeRange', observed=False).apply(calculate_npl_rate).reset_index(name='NPL_Rate')
    npl_dti = df_risk.groupby('DTIRange', observed=False).apply(calculate_npl_rate).reset_index(name='NPL_Rate')
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Plot NPL per Pendapatan
    sns.barplot(data=npl_income, x='IncomeRange', y='NPL_Rate', ax=axes[0], palette='Blues_r', hue='IncomeRange', legend=False)
    axes[0].axhline(y=5.0, color='red', linestyle='--', alpha=0.7, label='Batas Aman OJK (5%)')
    axes[0].set_title("NPL Rate (%) Berdasarkan Kelompok Pendapatan")
    axes[0].set_xlabel("Pendapatan Bulanan")
    axes[0].set_ylabel("NPL Rate (%)")
    axes[0].set_ylim(0, max(npl_income['NPL_Rate'].max() * 1.2, 7))
    for p in axes[0].patches:
        axes[0].annotate(f"{p.get_height():.1f}%", (p.get_x() + p.get_width() / 2., p.get_height() + 0.1),
                    ha='center', va='bottom', fontweight='bold')
    axes[0].legend()
                    
    # Plot NPL per DTI
    sns.barplot(data=npl_dti, x='DTIRange', y='NPL_Rate', ax=axes[1], palette='Oranges', hue='DTIRange', legend=False)
    axes[1].axhline(y=5.0, color='red', linestyle='--', alpha=0.7, label='Batas Aman OJK (5%)')
    axes[1].set_title("NPL Rate (%) Berdasarkan Rasio Utang (DTI)")
    axes[1].set_xlabel("Rasio Debt-to-Income")
    axes[1].set_ylabel("NPL Rate (%)")
    axes[1].set_ylim(0, max(npl_dti['NPL_Rate'].max() * 1.2, 7))
    for p in axes[1].patches:
        axes[1].annotate(f"{p.get_height():.1f}%", (p.get_x() + p.get_width() / 2., p.get_height() + 0.1),
                    ha='center', va='bottom', fontweight='bold')
    axes[1].legend()
                    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "npl_by_age_income.png"), bbox_inches='tight')
    plt.close()
    print("Visualisasi 'npl_by_age_income.png' berhasil disimpan.")

def build_credit_scorecard(df_risk):
    """
    Mengembangkan sistem Credit Scoring Scorecard sederhana berbasis poin (300 - 850)
    Sesuai dengan praktik risk management di lembaga keuangan.
    """
    print("\n--- 2. Pemodelan Credit Scorecard ---")
    
    # Bobot Skor Berdasarkan Profil Risiko
    base_score = 600
    
    # 1. Poin Berdasarkan Umur
    def get_age_points(age):
        if age < 25: return -40
        elif age <= 34: return 10
        elif age <= 49: return 30
        else: return 20
        
    # 2. Poin Berdasarkan Pendapatan
    def get_income_points(income):
        if income <= 5000000: return -10
        elif income <= 10000000: return 20
        else: return 50
        
    # 3. Poin Berdasarkan DTI Ratio
    def get_dti_points(dti):
        if dti < 0.20: return 40
        elif dti <= 0.30: return 10
        elif dti <= 0.40: return -30
        else: return -80
        
    # 4. Poin Berdasarkan Pekerjaan
    def get_emp_points(status):
        if status == "Full-time": return 40
        elif status == "Contract": return 10
        elif status == "Freelance": return -30
        else: return -70  # Unemployed
        
    # 5. Poin Berdasarkan Pinjaman Aktif Lain
    def get_loan_points(loans):
        if loans == 0: return 30
        elif loans == 1: return 10
        elif loans == 2: return -20
        else: return -80  # 3+
        
    # Kalkulasi skor kredit untuk setiap baris data
    scores = []
    for idx, row in df_risk.iterrows():
        score = base_score + \
                get_age_points(row['Age']) + \
                get_income_points(row['MonthlyIncome']) + \
                get_dti_points(row['DTI_Ratio']) + \
                get_emp_points(row['EmploymentStatus']) + \
                get_loan_points(row['OtherActiveLoans'])
        scores.append(score)
        
    df_risk['CreditScore'] = scores
    
    # Print rata-rata credit score nasabah yang bayar vs gagal bayar
    stats = df_risk.groupby('LoanStatus')['CreditScore'].agg(['mean', 'min', 'max', 'count'])
    print("\nStatistik Skor Kredit Berdasarkan Status Pinjaman:")
    print(stats.round(2))
    return df_risk

def plot_score_distribution(df_risk, output_dir):
    # 2. Grafik Distribusi Credit Score
    plt.figure(figsize=(10, 6))
    
    sns.kdeplot(
        data=df_risk[df_risk['LoanStatus'] == 'Paid'],
        x='CreditScore',
        fill=True,
        color=PRIMARY_COLOR,
        label='Paid (Lancar / Tepat Waktu)',
        alpha=0.5,
        linewidth=2
    )
    sns.kdeplot(
        data=df_risk[df_risk['LoanStatus'] == 'Default'],
        x='CreditScore',
        fill=True,
        color=DEFAULT_COLOR,
        label='Default (Gagal Bayar / NPL)',
        alpha=0.5,
        linewidth=2
    )
    
    plt.axvline(x=550, color='black', linestyle=':', linewidth=2, label='Batas Cut-off Skor Recomeded (550)')
    
    plt.title("Distribusi Skor Kredit Nasabah: Paid vs Default (Evaluasi Kemampuan Klasifikasi Model)")
    plt.xlabel("Credit Score (Skala 300 - 850)")
    plt.ylabel("Density")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "credit_score_distribution.png"), bbox_inches='tight')
    plt.close()
    print("Visualisasi 'credit_score_distribution.png' berhasil disimpan.")

def analyze_correlation(df_risk, output_dir):
    print("\n--- 3. Analisis Korelasi Faktor Risiko Keuangan ---")
    
    # Buat variabel dummy numerik untuk status default (Default = 1, Paid = 0)
    df_risk['IsDefault'] = (df_risk['LoanStatus'] == 'Default').astype(int)
    
    # Pilih kolom numerik untuk korelasi
    corr_cols = ['Age', 'MonthlyIncome', 'DTI_Ratio', 'OtherActiveLoans', 'RequestedAmount', 'CreditScore', 'IsDefault']
    corr_matrix = df_risk[corr_cols].corr()
    
    print("\nMatriks Korelasi dengan Status Gagal Bayar (IsDefault):")
    print(corr_matrix['IsDefault'].sort_values(ascending=False))
    
    # 3. Grafik Correlation Heatmap
    plt.figure(figsize=(9, 7))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5, vmin=-1.0, vmax=1.0)
    plt.title("Matriks Korelasi Faktor Risiko Finansial Nasabah")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "risk_feature_correlation.png"), bbox_inches='tight')
    plt.close()
    print("Visualisasi 'risk_feature_correlation.png' berhasil disimpan.")

def simulate_cutoff_tradeoff(df_risk, output_dir):
    print("\n--- 4. Simulasi Trade-off Cut-off Score (Kebijakan Kredit) ---")
    
    # Buat range cutoff dari 400 hingga 700 dengan kenaikan 25
    cutoffs = range(400, 701, 25)
    results = []
    
    for cutoff in cutoffs:
        # Nasabah yang disetujui (Skor >= Cutoff)
        approved_df = df_risk[df_risk['CreditScore'] >= cutoff]
        
        approval_rate = (len(approved_df) / len(df_risk)) * 100
        npl_rate = calculate_npl_rate(approved_df)
        
        results.append({
            'CutoffScore': cutoff,
            'ApprovalRate': approval_rate,
            'PortfolioNPL': npl_rate
        })
        
    df_cutoff = pd.DataFrame(results)
    print("\nTabel Trade-off Cut-off Score:")
    print(df_cutoff.round(2))
    
    # 4. Grafik Dual Axis: Approval Rate vs NPL Rate
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    color_approval = '#1f77b4'
    ax1.set_xlabel('Cut-off Credit Score')
    ax1.set_ylabel('Approval Rate (%)', color=color_approval)
    line1 = ax1.plot(df_cutoff['CutoffScore'], df_cutoff['ApprovalRate'], color=color_approval, marker='o', linewidth=2.5, label='Approval Rate (%)')
    ax1.tick_params(axis='y', labelcolor=color_approval)
    
    # Buat sumbu Y kedua
    ax2 = ax1.twinx()  
    color_npl = '#d62728'
    ax2.set_ylabel('Portfolio NPL Rate (%)', color=color_npl)
    line2 = ax2.plot(df_cutoff['CutoffScore'], df_cutoff['PortfolioNPL'], color=color_npl, marker='s', linewidth=2.5, label='Portfolio NPL Rate (%)')
    ax2.tick_params(axis='y', labelcolor=color_npl)
    
    # Tambahkan garis horizontal target OJK (5% NPL) & target manajemen (2% NPL)
    ax2.axhline(y=5.0, color='orange', linestyle=':', alpha=0.8, label='Batas OJK (5%)')
    ax2.axhline(y=2.0, color='green', linestyle='--', alpha=0.8, label='Target NPL Baru (2%)')
    
    # Gabungkan legenda dari kedua sumbu Y
    lines = line1 + line2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper center', bbox_to_anchor=(0.5, -0.15), ncol=2)
    
    # Sorot titik rekomendasi (Cutoff 550)
    rec_cutoff = 550
    rec_row = df_cutoff[df_cutoff['CutoffScore'] == rec_cutoff].iloc[0]
    ax1.plot(rec_cutoff, rec_row['ApprovalRate'], 'go', markersize=12, fillstyle='none', markeredgewidth=3)
    ax2.plot(rec_cutoff, rec_row['PortfolioNPL'], 'go', markersize=12, fillstyle='none', markeredgewidth=3)
    
    # Tambahkan teks rekomendasi
    plt.title(f"Simulasi Underwriting: Menemukan Skor Cut-off Optimal\nRekomendasi Cut-off: 550 (NPL: {rec_row['PortfolioNPL']:.2f}%, Approval: {rec_row['ApprovalRate']:.1f}%)")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "approval_vs_npl_tradeoff.png"), bbox_inches='tight')
    plt.close()
    print("Visualisasi 'approval_vs_npl_tradeoff.png' berhasil disimpan.")
    
    # Simpan hasil scorecard
    df_risk.to_csv(os.path.join(output_dir, "..", "data", "scorecard_results.csv"), index=False)

def main():
    base_dir = "d:/PORTOFOLIO/fintech_risk_project"
    data_dir = os.path.join(base_dir, "data")
    vis_dir = os.path.join(base_dir, "visualizations")
    
    risk_file = os.path.join(data_dir, "loan_portfolio_data.csv")
    
    if not os.path.exists(risk_file):
        print("Dataset portofolio pinjaman tidak ditemukan! Jalankan 'generate_risk_data.py' terlebih dahulu.")
        return
        
    df_risk = pd.read_csv(risk_file)
    
    run_npl_segment_analysis(df_risk, vis_dir)
    df_risk = build_credit_scorecard(df_risk)
    plot_score_distribution(df_risk, vis_dir)
    analyze_correlation(df_risk, vis_dir)
    simulate_cutoff_tradeoff(df_risk, vis_dir)
    
    print("\nAnalisis Risiko Kredit Fintech selesai.")

if __name__ == "__main__":
    main()
