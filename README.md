# Bell State Visualizer & Quantum Information Experiments

## Overview
This project is a collection of **Qiskit-based quantum computing experiments** demonstrating:
- Bell state creation & visualization
- Measurement in different bases (Z, X, Y)
- CHSH inequality & Bell violations
- Effect of noise on entanglement
- **Quantum Teleportation**
- **Superdense Coding**

It’s organized for use in **VS Code** with `.py` scripts and Jupyter notebooks for interactive labs.

---

## 📂 Project Structure
BellStateVisualizer/
├─ src/
│ ├─ bell_visualizer.py # Core Bell state toolkit
│ ├─ experiments.py # CHSH, noise, rotation experiments
│ ├─ teleportation.py # Teleportation circuit & CLI
│ ├─ superdense.py # Superdense coding circuit & CLI
│ └─ init.py
├─ notebooks/
│ ├─ bell_lab.ipynb # Step-by-step Bell lab
│ ├─ teleportation_lab.ipynb
│ ├─ superdense_lab.ipynb
│ └─ noise_vs_bell.ipynb
├─ requirements.txt
├─ README.md
└─ .venv/