# Charged Particle Simulator

A Tkinter-based GUI app to simulate and visualize a charged particle moving in electric and magnetic fields. It integrates the Lorentz force equations and renders a 3D trajectory with live speed/energy plots. You can export trajectory data to Excel.

## Requirements
- Python 3.9+

Install dependencies:
```bash
pip install -r requirements.txt
```

## Run
```bash
python sime.py
```
The app opens fullscreen. Use presets or enter your own parameters, then click "Run Simulation".

## Export Data
While the animation window is open, click "Save Data" to export an Excel file to `data/trajectory_<timestamp>.xlsx`.

## Notes
- Solver: `scipy.integrate.solve_ivp`
- Plots: Matplotlib 3D with an auxiliary speed/kinetic energy graph
- UI: Tkinter + ttk styles 