import os
import csv
import random
from datetime import datetime, timedelta

def create_directory_structure():
    base_dir = "d:/PORTOFOLIO/fintech_risk_project"
    dirs = [
        os.path.join(base_dir, "data"),
        os.path.join(base_dir, "scripts"),
        os.path.join(base_dir, "visualizations")
    ]
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"Created directory: {d}")
    return base_dir

def generate_risk_data(base_dir):
    random.seed(24)
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2026, 6, 30)
    delta = end_date - start_date
    days = delta.days + 1
    
    file_path = os.path.join(base_dir, "data", "loan_portfolio_data.csv")
    
    employment_statuses = ["Full-time", "Contract", "Freelance", "Unemployed"]
    regions = ["Jabodetabek", "Jawa Barat", "Jawa Timur", "Jawa Tengah", "Sumatera", "Sulawesi", "Kalimantan"]
    region_weights = [0.40, 0.20, 0.12, 0.08, 0.10, 0.06, 0.04]
    
    with open(file_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            "LoanID", "CustomerID", "ApplicationDate", "Age", "Gender", 
            "MonthlyIncome", "EmploymentStatus", "DTI_Ratio", 
            "OtherActiveLoans", "RequestedAmount", "DPD", "LoanStatus", "Region"
        ])
        
        tx_counter = 10001
        
        # Generate 5,000 applications
        for i in range(5000):
            loan_id = f"LN-{tx_counter}"
            cust_id = f"CUST-{tx_counter + 50000}"
            tx_counter += 1
            
            # Application Date distributed over 6 months
            app_offset = random.randint(0, days - 1)
            app_date = start_date + timedelta(days=app_offset)
            date_str = app_date.strftime("%Y-%m-%d")
            
            # Demographics
            age = random.choices(
                [random.randint(18, 24), random.randint(25, 34), random.randint(35, 49), random.randint(50, 65)],
                weights=[0.30, 0.45, 0.20, 0.05] # Lebih banyak nasabah muda / usia produktif awal
            )[0]
            
            gender = random.choices(["Male", "Female"], weights=[0.55, 0.45])[0]
            region = random.choices(regions, weights=region_weights)[0]
            
            # Financial profile
            # Income range: 3M IDR to 25M IDR
            income_choice = random.choices(
                [random.randint(3000000, 5000000), random.randint(5100000, 10000000), random.randint(10100000, 25000000)],
                weights=[0.40, 0.45, 0.15] # UMR / menengah bawah mendominasi pasar paylater
            )[0]
            
            # DTI (Debt-To-Income) Ratio: persentase cicilan terhadap penghasilan
            # Jika income kecil, DTI cenderung lebih besar
            if income_choice <= 5000000:
                dti = round(random.uniform(0.15, 0.70), 2)
            else:
                dti = round(random.uniform(0.05, 0.45), 2)
                
            emp_status = random.choices(employment_statuses, weights=[0.50, 0.30, 0.15, 0.05])[0]
            
            # Pinjaman aktif di P2P/Fintech lain
            other_loans = random.choices([0, 1, 2, 3, 4], weights=[0.40, 0.35, 0.15, 0.07, 0.03])[0]
            
            # Limit kredit yang diminta
            # Disesuaikan dengan monthly income
            req_amount = round(income_choice * random.uniform(0.2, 0.8), -5) # pembulatan ratusan ribu
            req_amount = min(max(req_amount, 1000000), 15000000) # limit 1jt - 15jt
            
            # Tentukan Default Probability berdasarkan Risk Factors
            # Baseline probability
            def_prob = 0.01 
            
            # Risk factor 1: Usia muda (18-24) impulsif
            if age < 25:
                def_prob += 0.04
                
            # Risk factor 2: Status Pekerjaan tidak stabil
            if emp_status == "Freelance":
                def_prob += 0.05
            elif emp_status == "Unemployed":
                def_prob += 0.12
            elif emp_status == "Contract":
                def_prob += 0.02
                
            # Risk factor 3: Debt-To-Income tinggi (Over-leverage)
            if dti > 0.40:
                def_prob += 0.15
            elif dti > 0.30:
                def_prob += 0.06
                
            # Risk factor 4: Gali lubang tutup lubang (banyak pinjaman aktif)
            if other_loans >= 3:
                def_prob += 0.20
            elif other_loans == 2:
                def_prob += 0.07
                
            # Efek Tren makroekonomi/kenaikan NPL di kuartal kedua (April-Juni 2026)
            is_q2 = app_date.month >= 4
            if is_q2:
                def_prob += 0.03 # Kenaikan risiko umum di pasar
                
            # Batasi probability maks 0.95, min 0.005
            def_prob = min(max(def_prob, 0.005), 0.95)
            
            # Status Penjualan/Loan
            is_default = random.random() < def_prob
            
            if is_default:
                loan_status = "Default"
                # Days Past Due (DPD) berkisar 90 hingga 120 hari untuk Default
                dpd = random.randint(90, 120)
            else:
                loan_status = "Paid"
                # Nasabah yang membayar tepat waktu DPD berkisar 0 hingga 15 hari
                dpd = random.choices(
                    [0, random.randint(1, 10), random.randint(11, 29)],
                    weights=[0.80, 0.15, 0.05]
                )[0]
                
            writer.writerow([
                loan_id, cust_id, date_str, age, gender, 
                income_choice, emp_status, dti, 
                other_loans, int(req_amount), dpd, loan_status, region
            ])
            
    print(f"Loan portfolio data generated successfully: {file_path}")

if __name__ == "__main__":
    base_path = create_directory_structure()
    generate_risk_data(base_path)
    print("All fake fintech risk data generation complete.")
