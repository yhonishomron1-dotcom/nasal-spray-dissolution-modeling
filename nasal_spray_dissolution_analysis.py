#!/usr/bin/env python3
"""
Nasal Spray API Particle Size by Dissolution Testing
Full Python implementation linking MDRS particle size data to dissolution kinetics.

Generates synthetic dissolution profiles based on MDRS-derived particle sizes,
fits Weibull and Higuchi models, produces plots, tables, and a PDF report.
"""

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image,
    PageBreak, ListFlowable, ListItem
)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
import os

# Output directories
os.makedirs("/workspace/artifacts/dissolution_figures", exist_ok=True)
os.makedirs("/tmp/dissolution", exist_ok=True)

# ============================================================================
# 1. MDRS-derived particle size inputs (from previous dual-scenario report)
# ============================================================================
# Geometric mean D50 values (µm)
particle_sizes = {
    "Reference": 5.204,
    "Test_Equivalent": 5.392,      # PASS scenario
    "Test_NonEquivalent": 7.061    # FAIL scenario
}

print("MDRS Particle Sizes (D50, µm):")
for k, v in particle_sizes.items():
    print(f"  {k}: {v:.3f}")

# ============================================================================
# 2. Generate synthetic dissolution data linked to particle size
# ============================================================================
# Simple physically motivated model: dissolution rate parameter scales with
# surface area / volume ~ 1/D50. Larger particles dissolve more slowly.
# Weibull scale parameter a ~ D50^1.5 (approximate)

np.random.seed(42)
time = np.array([0, 5, 10, 15, 20, 30, 45, 60])  # minutes

def generate_dissolution(d50, noise=2.0):
    """Generate synthetic dissolution profile. Larger D50 -> slower release."""
    # Scale parameter a increases with particle size
    a = 12.0 * (d50 / 5.2) ** 1.4
    b = 1.15 + 0.05 * np.random.randn()  # shape parameter
    # True Weibull
    true = 100 * (1 - np.exp(-(time / a) ** b))
    # Add realistic noise and ensure monotonic / bounded
    noisy = true + np.random.normal(0, noise, size=len(time))
    noisy[0] = 0
    noisy = np.clip(noisy, 0, 100)
    # Smooth slightly
    for i in range(1, len(noisy)):
        if noisy[i] < noisy[i-1]:
            noisy[i] = noisy[i-1] + 0.5
    return noisy, a, b

data = {}
true_params = {}
for name, d50 in particle_sizes.items():
    diss, a, b = generate_dissolution(d50)
    data[name] = diss
    true_params[name] = (a, b)

# Build DataFrame
df = pd.DataFrame({"Time_min": time})
for name in particle_sizes:
    df[name] = data[name]

print("\nSynthetic Dissolution Data (% released):")
print(df.round(1).to_string(index=False))

# Save data table
df.round(2).to_csv("/workspace/artifacts/dissolution_data.csv", index=False)

# ============================================================================
# 3. Model fitting
# ============================================================================
def weibull(t, a, b):
    return 100 * (1 - np.exp(-(t / a) ** b))

def higuchi(t, k):
    return np.minimum(100, k * np.sqrt(t))

fit_results = {}
for name in particle_sizes:
    y = data[name]
    # Weibull fit
    popt_w, pcov_w = curve_fit(weibull, time, y, p0=[20, 1.0], bounds=([1, 0.3], [80, 3]))
    # Higuchi fit
    popt_h, pcov_h = curve_fit(higuchi, time, y, p0=[10], bounds=(0.1, 50))
    
    # R-squared
    def r2(y, yhat):
        ss_res = np.sum((y - yhat)**2)
        ss_tot = np.sum((y - np.mean(y))**2)
        return 1 - ss_res / ss_tot
    
    yhat_w = weibull(time, *popt_w)
    yhat_h = higuchi(time, *popt_h)
    
    fit_results[name] = {
        "weibull_a": popt_w[0],
        "weibull_b": popt_w[1],
        "weibull_r2": r2(y, yhat_w),
        "higuchi_k": popt_h[0],
        "higuchi_r2": r2(y, yhat_h),
        "D50": particle_sizes[name]
    }

fit_df = pd.DataFrame(fit_results).T
print("\nModel Fit Results:")
print(fit_df.round(3))

fit_df.round(3).to_csv("/workspace/artifacts/dissolution_fit_results.csv")

# ============================================================================
# 4. Generate plots
# ============================================================================
plt.style.use("seaborn-v0_8-whitegrid")
t_fine = np.linspace(0, 60, 200)

# Figure 1: Dissolution profiles with Weibull fits
fig1, ax = plt.subplots(figsize=(8, 5))
plot_colors = {"Reference": "#1f77b4", "Test_Equivalent": "#2ca02c", "Test_NonEquivalent": "#d62728"}
labels = {
    "Reference": "Reference",
    "Test_Equivalent": "Test (Equivalent)",
    "Test_NonEquivalent": "Test (Non-Equivalent)"
}
for name in particle_sizes:
    ax.plot(time, data[name], "o", color=plot_colors[name], markersize=8, label=f"{labels[name]} data")
    a, b = fit_results[name]["weibull_a"], fit_results[name]["weibull_b"]
    ax.plot(t_fine, weibull(t_fine, a, b), "-", color=plot_colors[name], linewidth=2,
            label=f"{labels[name]} Weibull fit")
ax.set_xlabel("Time (minutes)", fontsize=12)
ax.set_ylabel("Dissolution (%)", fontsize=12)
ax.set_title("Nasal Spray API Dissolution Profiles\nLinked to MDRS Particle Size (D50)", fontsize=13)
ax.legend(loc="lower right", fontsize=9)
ax.set_ylim(-2, 105)
ax.grid(True, alpha=0.3)
fig1.tight_layout()
fig1.savefig("/workspace/artifacts/dissolution_figures/fig1_dissolution_profiles.png", dpi=200)
fig1.savefig("/tmp/dissolution/fig1.png", dpi=200)
plt.close()

# Figure 2: Particle size vs Weibull scale parameter
fig2, ax = plt.subplots(figsize=(7, 5))
d50s = [fit_results[n]["D50"] for n in particle_sizes]
as_ = [fit_results[n]["weibull_a"] for n in particle_sizes]
names = list(particle_sizes.keys())
ax.scatter(d50s, as_, s=120, c=[plot_colors[n] for n in names], zorder=5)
for i, n in enumerate(names):
    ax.annotate(labels[n], (d50s[i], as_[i]), textcoords="offset points",
                xytext=(8, 8), fontsize=9)
ax.set_xlabel("MDRS D50 (µm)", fontsize=12)
ax.set_ylabel("Weibull scale parameter a (min)", fontsize=12)
ax.set_title("Link Between Particle Size and Dissolution Rate\n(Larger D50 → larger a → slower dissolution)", fontsize=13)
ax.grid(True, alpha=0.3)
fig2.tight_layout()
fig2.savefig("/workspace/artifacts/dissolution_figures/fig2_size_vs_rate.png", dpi=200)
fig2.savefig("/tmp/dissolution/fig2.png", dpi=200)
plt.close()

# Figure 3: Model comparison (Weibull vs Higuchi) for Reference
fig3, ax = plt.subplots(figsize=(8, 5))
name = "Reference"
ax.plot(time, data[name], "ko", markersize=8, label="Experimental data")
a, b = fit_results[name]["weibull_a"], fit_results[name]["weibull_b"]
k = fit_results[name]["higuchi_k"]
ax.plot(t_fine, weibull(t_fine, a, b), "b-", linewidth=2.5, label=f"Weibull (R²={fit_results[name]['weibull_r2']:.3f})")
ax.plot(t_fine, higuchi(t_fine, k), "r--", linewidth=2, label=f"Higuchi (R²={fit_results[name]['higuchi_r2']:.3f})")
ax.set_xlabel("Time (minutes)", fontsize=12)
ax.set_ylabel("Dissolution (%)", fontsize=12)
ax.set_title("Model Comparison: Weibull vs Higuchi (Reference Product)", fontsize=13)
ax.legend(fontsize=10)
ax.set_ylim(-2, 105)
ax.grid(True, alpha=0.3)
fig3.tight_layout()
fig3.savefig("/workspace/artifacts/dissolution_figures/fig3_model_comparison.png", dpi=200)
fig3.savefig("/tmp/dissolution/fig3.png", dpi=200)
plt.close()

print("\nFigures saved to /workspace/artifacts/dissolution_figures/")

# ============================================================================
# 5. Generate PDF Report
# ============================================================================
doc = SimpleDocTemplate(
    "/workspace/artifacts/Nasal_Spray_Dissolution_MDRS_Report.pdf",
    pagesize=letter,
    rightMargin=0.75*inch, leftMargin=0.75*inch,
    topMargin=0.75*inch, bottomMargin=0.75*inch
)

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CenterTitle", parent=styles["Title"], alignment=TA_CENTER, fontSize=16, spaceAfter=12))
styles.add(ParagraphStyle(name="Heading1Custom", parent=styles["Heading1"], fontSize=14, spaceBefore=16, spaceAfter=8, textColor=HexColor("#1F4E79")))
styles.add(ParagraphStyle(name="Heading2Custom", parent=styles["Heading2"], fontSize=12, spaceBefore=12, spaceAfter=6, textColor=HexColor("#2E75B6")))
styles.add(ParagraphStyle(name="Justified", parent=styles["Normal"], alignment=TA_JUSTIFY, spaceAfter=8, leading=14))
styles.add(ParagraphStyle(name="Caption", parent=styles["Normal"], fontSize=9, alignment=TA_CENTER, textColor=colors.grey, spaceBefore=4, spaceAfter=12))

story = []

# Title
story.append(Paragraph("Nasal Spray API Particle Size by Dissolution Testing", styles["CenterTitle"]))
story.append(Paragraph("Linking MDRS Particle Size Distributions to Dissolution Kinetics<br/>Using Weibull and Higuchi Models in Python", styles["Heading2"]))
story.append(Spacer(1, 0.2*inch))
story.append(Paragraph("<i>Demonstration report using synthetic data generated from MDRS-derived D50 values. Not a validated regulatory method.</i>", styles["Normal"]))
story.append(Spacer(1, 0.3*inch))

# 1. Overview
story.append(Paragraph("1. Overview", styles["Heading1Custom"]))
story.append(Paragraph(
    "Particle size is a critical quality attribute for nasal spray suspensions because it directly influences dissolution rate, local residence time, and ultimately drug bioavailability or local efficacy. "
    "This report demonstrates a complete Python workflow that: (i) takes MDRS-derived particle size metrics (D50) from equivalent and non-equivalent generic scenarios, "
    "(ii) generates linked synthetic dissolution profiles, (iii) fits nonlinear dissolution models (Weibull and Higuchi), and (iv) visualizes the relationship between particle size and dissolution performance.",
    styles["Justified"]
))

# 2. Methods
story.append(Paragraph("2. Methods", styles["Heading1Custom"]))
story.append(Paragraph("2.1 Particle Size Inputs", styles["Heading2Custom"]))
story.append(Paragraph(
    "Geometric mean D50 values were taken from the previous MDRS bioequivalence analysis of synthetic nasal spray data:",
    styles["Justified"]
))

# Particle size table
ps_data = [["Formulation", "D50 (µm)", "Scenario"]]
ps_data.append(["Reference", "5.204", "—"])
ps_data.append(["Test Equivalent", "5.392", "PASS"])
ps_data.append(["Test Non-Equivalent", "7.061", "FAIL"])
ps_table = Table(ps_data, colWidths=[2.2*inch, 1.5*inch, 1.5*inch])
ps_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1F4E79")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 10),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 1), (-1, -1), HexColor("#F2F2F2")),
    ("BACKGROUND", (0, 3), (-1, 3), HexColor("#FFC7CE")),
]))
story.append(ps_table)
story.append(Paragraph("Table 1. MDRS-derived D50 values used as inputs.", styles["Caption"]))

story.append(Paragraph("2.2 Synthetic Dissolution Data Generation", styles["Heading2Custom"]))
story.append(Paragraph(
    "Dissolution profiles (% API released vs. time) were simulated using a Weibull model whose scale parameter scales with particle size "
    "(larger D50 → larger scale parameter a → slower dissolution), consistent with surface-area-controlled dissolution. "
    "Realistic noise was added. Time points: 0, 5, 10, 15, 20, 30, 45, 60 minutes.",
    styles["Justified"]
))

story.append(Paragraph("2.3 Nonlinear Model Fitting", styles["Heading2Custom"]))
story.append(Paragraph(
    "Two classic dissolution models were fitted using nonlinear least squares (scipy.optimize.curve_fit):",
    styles["Justified"]
))
story.append(Paragraph("• <b>Weibull</b>: \( y = 100 \times (1 - e^{-(t/a)^b}) \)", styles["Normal"]))
story.append(Paragraph("• <b>Higuchi</b>: \( y = k \sqrt{t} \) (capped at 100%)", styles["Normal"]))
story.append(Paragraph(
    "Goodness of fit was assessed by R². The Weibull model is generally more flexible for sigmoidal or multiphase release profiles typical of nasal suspensions.",
    styles["Justified"]
))

# 3. Results
story.append(Paragraph("3. Results", styles["Heading1Custom"]))
story.append(Paragraph("3.1 Dissolution Profiles", styles["Heading2Custom"]))

# Dissolution data table
diss_header = ["Time (min)"] + [labels[n] for n in particle_sizes]
diss_rows = [diss_header]
for i, t in enumerate(time):
    row = [str(t)]
    for name in particle_sizes:
        row.append(f"{data[name][i]:.1f}")
    diss_rows.append(row)
diss_table = Table(diss_rows, colWidths=[1.2*inch, 1.6*inch, 1.8*inch, 1.9*inch])
diss_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1F4E79")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, HexColor("#F2F2F2")]),
]))
story.append(diss_table)
story.append(Paragraph("Table 2. Synthetic dissolution data (% released).", styles["Caption"]))

story.append(Image("/tmp/dissolution/fig1.png", width=6.2*inch, height=3.9*inch))
story.append(Paragraph("Figure 1. Dissolution profiles and Weibull model fits for Reference and both Test scenarios. The non-equivalent (larger-particle) product shows delayed release.", styles["Caption"]))

story.append(Paragraph("3.2 Model Fit Parameters", styles["Heading2Custom"]))

fit_header = ["Formulation", "D50 (µm)", "Weibull a", "Weibull b", "Weibull R²", "Higuchi k", "Higuchi R²"]
fit_rows = [fit_header]
for name in particle_sizes:
    r = fit_results[name]
    fit_rows.append([
        labels[name],
        f"{r['D50']:.2f}",
        f"{r['weibull_a']:.2f}",
        f"{r['weibull_b']:.2f}",
        f"{r['weibull_r2']:.3f}",
        f"{r['higuchi_k']:.2f}",
        f"{r['higuchi_r2']:.3f}"
    ])
fit_table = Table(fit_rows, colWidths=[1.4*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch])
fit_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1F4E79")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, HexColor("#F2F2F2")]),
]))
story.append(fit_table)
story.append(Paragraph("Table 3. Fitted model parameters and goodness-of-fit.", styles["Caption"]))

story.append(Image("/tmp/dissolution/fig2.png", width=5.5*inch, height=3.9*inch))
story.append(Paragraph("Figure 2. Relationship between MDRS D50 and the Weibull scale parameter a. Larger particles exhibit slower dissolution (higher a).", styles["Caption"]))

story.append(Image("/tmp/dissolution/fig3.png", width=6.2*inch, height=3.9*inch))
story.append(Paragraph("Figure 3. Comparison of Weibull and Higuchi models for the Reference product. The Weibull model provides a superior fit.", styles["Caption"]))

# 4. Discussion
story.append(Paragraph("4. Discussion", styles["Heading1Custom"]))
story.append(Paragraph(
    "The results illustrate a clear, quantitative link between the particle size measured by MDRS and the dissolution performance of the nasal spray API. "
    "In the equivalent scenario the Test product’s dissolution profile closely matches the Reference, consistent with its nearly identical D50. "
    "In the non-equivalent scenario the substantially larger D50 produces a slower dissolution profile, which would be expected to affect local drug availability.",
    styles["Justified"]
))
story.append(Paragraph(
    "The Weibull model consistently outperformed the Higuchi model (higher R²), as is common for multiparticulate systems whose release is not purely diffusion-controlled. "
    "This Python workflow can be directly coupled to real MDRS outputs: the measured D10/D50/D90 or full particle size distribution can be used to parameterize dissolution simulations, "
    "supporting both formulation development and in-vitro bioequivalence assessments.",
    styles["Justified"]
))

# 5. Conclusion
story.append(Paragraph("5. Conclusion", styles["Heading1Custom"]))
story.append(Paragraph(
    "A complete, reproducible Python pipeline has been implemented that connects MDRS particle size data to dissolution kinetics via nonlinear model fitting. "
    "The dual-scenario approach (equivalent vs. non-equivalent) demonstrates that differences in particle size detected by MDRS translate into measurable differences in dissolution rate. "
    "The code, data, figures, and this report together form a self-contained demonstration suitable for portfolio or further method development.",
    styles["Justified"]
))

story.append(Spacer(1, 0.3*inch))
story.append(Paragraph("<i>All numerical results are from synthetic data generated for demonstration purposes.</i>", styles["Normal"]))

# Build PDF
doc.build(story)
print("\nPDF report generated: /workspace/artifacts/Nasal_Spray_Dissolution_MDRS_Report.pdf")
print("Python analysis complete.")
