# Nasal Spray Dissolution Modeling

Python-based modeling of nasal spray dissolution kinetics using Morphologically Directed Raman Spectroscopy (MDRS) particle size data, dissolution profile analysis, kinetic model fitting, and bioequivalence-focused assessment.

---

## Overview

This project investigates the relationship between particle size distribution and dissolution behavior in nasal spray drug products. Using experimental dissolution data and MDRS-derived particle size measurements, the workflow applies mathematical and statistical modeling approaches to characterize dissolution performance and compare formulation behavior.

The project demonstrates how computational analysis can support pharmaceutical development by linking particle size characteristics to dissolution kinetics and potential bioequivalence outcomes.

---

## Objectives

- Analyze dissolution performance of nasal spray formulations.
- Investigate the relationship between particle size and dissolution rate.
- Apply kinetic models to dissolution data.
- Compare model performance and goodness-of-fit.
- Generate publication-quality visualizations.
- Support bioequivalence-focused pharmaceutical assessment.

---

## Repository Structure

```text
nasal-spray-dissolution-modeling/
│
├── nasal_spray_dissolution_analysis.py
├── dissolution_data.csv
├── dissolution_fit_results.csv
├── Nasal_Spray_Dissolution_MDRS_Report.pdf
│
├── fig1_dissolution_profiles.png
├── fig2_size_vs_rate.png
├── fig3_model_comparison.png
│
└── README.md
```

---

## Methodology

### 1. Particle Size Characterization

Particle size data obtained using Morphologically Directed Raman Spectroscopy (MDRS) are used to characterize the physical properties of nasal spray particles.

Metrics may include:

- D10
- D50
- D90
- Particle size distribution characteristics

### 2. Dissolution Analysis

Experimental dissolution data are processed and visualized to evaluate formulation performance across time.

Outputs include:

- Dissolution curves
- Comparative formulation analysis
- Dissolution rate estimation

### 3. Kinetic Model Fitting

The project implements commonly used pharmaceutical dissolution models.

#### Weibull Model

The Weibull model provides a flexible empirical description of dissolution behavior and is widely used in formulation development.

#### Higuchi Model

The Higuchi model describes diffusion-controlled drug release and provides a mechanistic interpretation of dissolution processes.

### 4. Statistical Assessment

Model performance is evaluated through:

- Curve fitting metrics
- Goodness-of-fit evaluation
- Comparative model assessment

### 5. Bioequivalence Evaluation

Results are interpreted within a bioequivalence-focused framework to assess similarity between formulations and their potential impact on drug product performance.

---

## Example Outputs

### Dissolution Profiles

Visualization of cumulative dissolution versus time to compare formulation performance.

### Particle Size vs Dissolution Rate

Correlation analysis between MDRS particle size measurements and dissolution behavior.

### Model Comparison

Comparison of Weibull and Higuchi model fits to determine the most appropriate kinetic description.

---

## Technologies Used

- Python
- NumPy
- Pandas
- SciPy
- Matplotlib

---

## Scientific Areas

- Pharmaceutical Sciences
- Drug Product Development
- Dissolution Testing
- Bioequivalence Assessment
- Analytical Chemistry
- Particle Characterization
- Data Science
- Computational Modeling

---

## Potential Applications

- Nasal drug product development
- Generic drug assessment
- Formulation optimization
- Pharmaceutical R&D
- Regulatory science
- Bioequivalence investigations

---

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/yhonishomron1-dotcom/nasal-spray-dissolution-modeling.git
cd nasal-spray-dissolution-modeling
```

### Install Dependencies

```bash
pip install numpy pandas scipy matplotlib
```

### Run the Analysis

```bash
python nasal_spray_dissolution_analysis.py
```

---

## Results

The analysis demonstrates how MDRS-derived particle size measurements can be integrated with dissolution testing data and kinetic modeling approaches to provide quantitative insight into formulation performance.

The workflow serves as an example of applying pharmaceutical science, analytical chemistry, statistics, and Python programming to a real-world drug product evaluation problem.

---

## Author

**Yhoni David Hilton-Shomron**  
BSc (Hons), MSc, RSci

Analytical Chemistry | Pharmaceutical Science | Data Analysis | Scientific Computing

---

## License

This project is licensed under the MIT License.
