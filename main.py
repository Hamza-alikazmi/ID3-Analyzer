import customtkinter as ctk
from tkinter import filedialog
import pandas as pd
import math
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class LinuxInfoGain(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ID3 Analyzer - Linux Edition")
        self.geometry("900x650")
        self.df = None

        # --- Sidebar for controls ---
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        
        self.label_nav = ctk.CTkLabel(self.sidebar, text="DATASET CONTROLS", font=("Arial", 16, "bold"))
        self.label_nav.pack(pady=(20, 10))

        self.btn_load = ctk.CTkButton(self.sidebar, text="Load CSV File", command=self.load_csv)
        self.btn_load.pack(pady=20, padx=20)

        # Target Selection
        self.label_target = ctk.CTkLabel(self.sidebar, text="Target Column (Label)")
        self.label_target.pack(pady=(10, 0))
        self.combo_target = ctk.CTkComboBox(self.sidebar, values=[], state="readonly", width=200)
        self.combo_target.set("Select Target") 
        self.combo_target.pack(pady=10, padx=20)

        # Feature Selection
        self.label_feat = ctk.CTkLabel(self.sidebar, text="Feature to Split")
        self.label_feat.pack(pady=(10, 0))
        self.combo_feat = ctk.CTkComboBox(self.sidebar, values=[], state="readonly", width=200)
        self.combo_feat.set("Select Feature")
        self.combo_feat.pack(pady=10, padx=20)

        # Run Button
        self.btn_run = ctk.CTkButton(self.sidebar, text="Calculate Gain", 
                                     fg_color="#2ecc71", hover_color="#27ae60", 
                                     command=self.calculate)
        self.btn_run.pack(pady=30, padx=20)

        self.btn_clear = ctk.CTkButton(self.sidebar, text="Clear Console", 
                                       fg_color="transparent", border_width=1, 
                                       command=lambda: self.output.delete("0.0", "end"))
        self.btn_clear.pack(pady=10, padx=20)

        # --- Main Output Area ---
        self.output = ctk.CTkTextbox(self, corner_radius=10, font=("Monospace", 14), border_width=2)
        self.output.pack(side="right", fill="both", expand=True, padx=20, pady=20)

    def load_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if path:
            try:
                self.df = pd.read_csv(path)
                cols = list(self.df.columns)
                
                # Update ComboBox values and reset to Hints
                self.combo_target.configure(values=cols)
                self.combo_target.set("Select Target")
                
                self.combo_feat.configure(values=cols)
                self.combo_feat.set("Select Feature")
                
                self.output.insert("end", f">>> Successfully loaded: {os.path.basename(path)}\n")
                self.output.see("end")
            except Exception as e:
                self.output.insert("end", f"[!] Error loading CSV: {str(e)}\n")

    def entropy(self, s):
        if s.empty: return 0
        res = s.value_counts(normalize=True)
        return -sum(p * math.log2(p) for p in res if p > 0)

    def calculate(self):
        # 1. Safety Checks
        if self.df is None:
            self.output.insert("end", "[!] Error: No dataset loaded.\n")
            return

        t_col = self.combo_target.get()
        f_col = self.combo_feat.get()

        if t_col == "Select Target" or f_col == "Select Feature":
            self.output.insert("end", "[!] Error: Please select valid columns from the dropdowns.\n")
            return

        try:
            # 2. Perform Calculations
            parent_ent = self.entropy(self.df[t_col])
            weighted_ent = 0
            total_rows = len(self.df)
            
            report = f"\n--- Analysis: {f_col} splitting {t_col} ---\n"
            report += f"Parent Entropy: {parent_ent:.4f}\n"
            report += f"{'-'*45}\n"
            
            for val, group in self.df.groupby(f_col):
                ent = self.entropy(group[t_col])
                weight = len(group) / total_rows
                weighted_ent += weight * ent
                report += f"Value '{val}': Entropy={ent:.4f} | Weight={weight:.2f} (n={len(group)})\n"
                
            gain = parent_ent - weighted_ent
            report += f"{'-'*45}\n"
            report += f"Weighted Entropy:  {weighted_ent:.4f}\n"
            report += f"INFORMATION GAIN: {gain:.4f}\n"
            
            self.output.insert("end", report)
            self.output.see("end") # Auto-scroll to bottom
            
        except Exception as e:
            self.output.insert("end", f"[!] Calculation Error: {str(e)}\n")

if __name__ == "__main__":
    app = LinuxInfoGain()
    app.mainloop()
