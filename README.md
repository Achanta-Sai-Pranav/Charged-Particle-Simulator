# Charged Particle Simulator

A desktop GUI application built with Tkinter to simulate and visualize the motion of a charged particle in electric and magnetic fields using the Lorentz force. It integrates the equations of motion numerically and renders a 3D trajectory along with live speed and kinetic energy plots. Trajectories can be exported to Excel for further analysis.

## Features
- **Modern GUI**: Clean Tkinter + ttk interface with fullscreen layout
- **Presets**: Quick-start configurations (e.g., Electron in B field, Proton in E field)
- **Custom Parameters**: Enter charge, mass, E-field components (Ex, Ey, Ez), B-field components (Bx, By, Bz), and initial velocity (Vx, Vy, Vz)
- **Live Calculations**: Instant display of E, B, V magnitudes and characteristic frequencies (ω) as you type
- **3D Animation**: Real-time 3D trajectory visualization (Matplotlib) with pause/resume and auto-fit
- **Speed & Energy Graph**: Synchronized plot of speed and kinetic energy vs time
- **Data Export**: Save trajectory and velocity time series to Excel (`.xlsx`) in `data/`
- **Input Validation**: Accepts scientific notation like `1e6`, `1x10^6`, or `1.6x10^-19` with range hints

## Requirements
- Python 3.9+

Install dependencies:
```bash
pip install -r requirements.txt
```

Required packages:
- numpy, scipy, matplotlib, pandas, openpyxl

## Run
```bash
python sime.py
```
The app opens fullscreen. Use a preset or enter your own parameters, then click "Run Simulation" (top-left).

## Usage Guide
- **Input fields**: Use scientific notation (e.g., `1e6`, `1x10^6`, `9.1x10^-31`). Field hints show valid ranges.
- **Live formulas**: Right panel displays computed magnitudes and ω values as you modify inputs.
- **Run Simulation**: Numerically integrates the motion using `scipy.integrate.solve_ivp` and opens an animation window.
- **3D View Controls**:
  - Auto-Fit: Adjusts axes to include the full trajectory
  - Pause/Resume: Toggle playback
  - Reset: Re-runs the simulation with current inputs
  - Exit: Closes the animation window
- **Speed/Energy Graph**: Right panel in the animation window shows speed and kinetic energy vs time with a toolbar for zoom/pan.

## Presets Included
- **Electron in B Field**: Circular/spiral motion dominated by magnetic field
- **Proton in E Field**: Linear acceleration driven by electric field
- **Custom Example**: Non-zero E and B with oblique initial velocity

## Data Export
- Click **Save Data** in the animation window to export a spreadsheet to `data/trajectory_<timestamp>.xlsx`.
- Columns: `x, y, z, vx, vy, vz, t`

## Troubleshooting
- If the window does not open, ensure Python and all requirements are installed:
  ```bash
  python --version
  pip show numpy scipy matplotlib pandas openpyxl
  ```
- If Excel export fails, verify you have write permission to the `data/` folder and that `openpyxl` is installed.
- If the solver fails, try reducing field strengths or initial speeds; ensure `|v| < 3e8 m/s`.

## Notes
- Physics model: Non-relativistic Lorentz force with constant uniform E and B fields
- Integrator: `solve_ivp` with dense time sampling over a short window (default 0 to 1e-7 s)
- All UI colors, fonts, and limits can be customized in `build_ui()` of `sime.py` 