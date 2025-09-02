# =============================================================
#  Charged Particle Simulator
#  Simulates and visualizes the motion of a charged particle
#  in electric and magnetic fields .
# =============================================================
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk  # <-- Add ttk for modern widgets
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
import re
import os
import time
import pandas as pd

c = 3e8  # Speed of light in m/s
a = 50   # Scale constant

# Helper to parse scientific notation
def parse_scientific(value, name):
    try:
        value = value.strip().lower().replace('×', 'x')
        value = re.sub(r'x\s*10\^', 'e', value)
        value = re.sub(r'\((.*?)\)', r'\1', value)
        return float(value)
    except ValueError:
        raise ValueError(f"{name} must be a number like 1e6 or 1x10^6.")

# Helper to format numbers in x10^ notation
def format_x10(value):
    if value == 0:
        return '0'
    exponent = int(np.floor(np.log10(abs(value))))
    coeff = value / 10**exponent
    if abs(exponent) < 3:
        return f"{value:g}"
    return f"{coeff:.2f}x10^{exponent}"

class SimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Charged Particle Simulator")
        self.root.attributes('-fullscreen', True)

        self.entries = {}
        self.vars = {}
        self.formula_labels = {}

        self.build_ui()
        self.bind_traces()

    def build_ui(self):
       
        BG_MAIN = '#fff6e5'         
        BG_LEFT = '#ffe0b2'         
        BG_RIGHT = '#e3eaf2'        
        ACCENT = '#1a237e'          
        BTN_BG = '#ff9800'         
        BTN_FG = 'white'
        ENTRY_BG = '#ffffff'
        ENTRY_FG = '#222'
        TITLE_FONT = ("Segoe UI", 18, "bold")
        LABEL_FONT = ("Segoe UI", 12)
        HINT_FONT = ("Segoe UI", 9)
        FORMULA_FONT = ("Consolas", 14)
        UNIFORM_PADX = 12
        UNIFORM_PADY = 8
        ENTRY_WIDTH = 18
        LABEL_WIDTH = 18
        HINT_WIDTH = 28
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TFrame', background=BG_MAIN)
        style.configure('TLabel', background=BG_MAIN, font=LABEL_FONT)
        style.configure('TButton', font=("Segoe UI", 12), padding=6)
        style.configure('Accent.TButton', background=ACCENT, foreground='white')
        style.configure('TEntry', fieldbackground=ENTRY_BG, foreground=ENTRY_FG)
        style.configure('TCombobox', fieldbackground=ENTRY_BG, foreground=ENTRY_FG)

        self.root.configure(bg=BG_MAIN)

        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True)
        container.configure(style='TFrame')

        # --- Project Title Header ---
        header_label = tk.Label(container, text="Charged Particle Simulator", font=("Segoe UI", 28, "bold"), bg=BG_MAIN, fg=ACCENT, anchor='center')
        header_label.pack(pady=(24, 8))

        # --- Run Simulation Button in Header (top left) ---
        btn_run = ttk.Button(self.root, text="Run Simulation", command=self.run_simulation, style='Accent.TButton', width=16)
        btn_run.place(relx=0.01, rely=0.01, anchor="nw")
        btn_run.bind("<Enter>", lambda e: btn_run.configure(style='TButton'))
        btn_run.bind("<Leave>", lambda e: btn_run.configure(style='Accent.TButton'))

        # --- Add vertical space below header ---
        tk.Frame(container, height=6, bg=BG_MAIN).pack()

        preset_var = tk.StringVar(value="Select Preset")
        presets = {
            "Electron in B Field": {
                "q": "1.6x10^-19", "m": "9.1x10^-31",
                "Bx": "0.1", "By": "0", "Bz": "0",
                "Ex": "0", "Ey": "0", "Ez": "0",
                "Vx": "1e6", "Vy": "0", "Vz": "0"
            },
            "Proton in E Field": {
                "q": "1.6x10^-19", "m": "1.67x10^-27",
                "Bx": "0", "By": "0", "Bz": "0",
                "Ex": "1e5", "Ey": "0", "Ez": "0",
                "Vx": "0", "Vy": "0", "Vz": "0"
            },
            "Custom Example": {
                "q": "2e-19", "m": "5e-27",
                "Bx": "0.05", "By": "0.05", "Bz": "0.05",
                "Ex": "1e4", "Ey": "5e3", "Ez": "1e4",
                "Vx": "2e6", "Vy": "1e6", "Vz": "1e6"
            }
        }

        def load_preset(*_):
            selected = preset_var.get()
            if selected in presets:
                for key, val in presets[selected].items():
                    self.vars[key].set(val)

        # --- Use ttk.Combobox for presets ---
        preset_combo = ttk.Combobox(container, textvariable=preset_var, values=list(presets.keys()), state="readonly", font=LABEL_FONT, width=30)
        preset_combo.pack(pady=(0, 18))  # More space below preset
        preset_combo.bind("<<ComboboxSelected>>", load_preset)
        preset_combo.configure(justify='center')

        # --- Main frames with border and background for grouping ---
        main_frame = tk.Frame(container, bg="#f5f7fa", bd=2, relief="ridge")
        main_frame.pack(fill="both", expand=True, padx=40, pady=20)
        main_frame.columnconfigure(0, weight=1, uniform="main")
        main_frame.columnconfigure(1, weight=1, uniform="main")
        main_frame.rowconfigure(0, weight=1)

        left_frame = tk.Frame(main_frame, bg=BG_LEFT, padx=20, pady=20, bd=1, relief="groove")
        right_frame = tk.Frame(main_frame, bg=BG_RIGHT, padx=20, pady=20, bd=1, relief="groove")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 20), pady=10)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(20, 0), pady=10)

        # --- Left panel ---
        title_left = tk.Label(left_frame, text="Enter Physical Parameters", font=TITLE_FONT, bg=BG_LEFT, fg=ACCENT, anchor='center', width=40)
        title_left.grid(row=1, column=0, columnspan=3, pady=(0, 18), sticky="ew")
        left_frame.config(relief='groove', borderwidth=2)
        self.fields = [
            ("Charge (q)", "q", "C", "e.g. 1.6x10^-19", 1e-21, 1e-17),
            ("Mass (m)", "m", "kg", "e.g. 9.1x10^-31", 1e-32, 1e-25),
            ("Bx", "Bx", "T", "0 to 10", 0, 10),
            ("By", "By", "T", "", -10, 10),
            ("Bz", "Bz", "T", "", -10, 10),
            ("Ex", "Ex", "V/m", "0 to 1e7", 0, 1e7),
            ("Ey", "Ey", "V/m", "", -1e7, 1e7),
            ("Ez", "Ez", "V/m", "", -1e7, 1e7),
            ("Vx", "Vx", "m/s", "< 3e8", 0, c),
            ("Vy", "Vy", "m/s", "", -c, c),
            ("Vz", "Vz", "m/s", "", -c, c),
        ]

        for i, (label, key, unit, hint, minval, maxval) in enumerate(self.fields, start=2):
            var = tk.StringVar()
            self.vars[key] = var
            ttk.Label(left_frame, text=f"{label} [{unit}]", font=LABEL_FONT, background=BG_LEFT, foreground=ACCENT, width=LABEL_WIDTH, anchor='e').grid(row=i, column=0, sticky="e", pady=UNIFORM_PADY, padx=UNIFORM_PADX)
            entry = ttk.Entry(left_frame, textvariable=var, width=ENTRY_WIDTH, font=LABEL_FONT)
            entry.grid(row=i, column=1, pady=UNIFORM_PADY, padx=UNIFORM_PADX)
            entry.configure(style='TEntry')
            # Format minval and maxval in x10^ notation
            min_str = format_x10(minval)
            max_str = format_x10(maxval)
            tk.Label(left_frame, text=f"{hint}\n(min={min_str}, max={max_str})", fg="gray", font=HINT_FONT, bg=BG_LEFT, width=HINT_WIDTH, anchor='w', justify='left').grid(row=i, column=2, sticky="w", pady=UNIFORM_PADY, padx=UNIFORM_PADX)
            self.entries[key] = entry

        # --- Right panel ---
        title_right = tk.Label(right_frame, text="Physics Calculations", font=TITLE_FONT, bg=BG_RIGHT, fg=ACCENT, anchor='center', width=40)
        title_right.pack(pady=(0, 18), fill='x')
        self.formula_frame = tk.Frame(right_frame, bg=BG_RIGHT)
        self.formula_frame.pack(pady=10, fill='x')

        formulas = [
            ("E = √(Ex² + Ey² + Ez²)", "E"),
            ("B = √(Bx² + By² + Bz²)", "B"),
            ("V = √(Vx² + Vy² + Vz²)", "V"),
            ("ω = (q/m)*(E/c)*a (if B=0)", "omega_e"),
            ("ω = (q/m)*B*(1/a) (if B≠0)", "omega_b"),
        ]

        for formula, key in formulas:
            label = tk.Label(self.formula_frame, text=f"{formula} = ---", font=FORMULA_FONT, bg=BG_RIGHT, fg=ACCENT, anchor='w', width=48)
            label.pack(anchor="w", pady=UNIFORM_PADY)
            self.formula_labels[key] = label

        # --- Exit Button ---
        btn_exit = ttk.Button(self.root, text="Exit", command=self.root.destroy, style='Accent.TButton', width=12)
        btn_exit.place(relx=0.98, rely=0.01, anchor="ne")
        btn_exit.bind("<Enter>", lambda e: btn_exit.configure(style='TButton'))
        btn_exit.bind("<Leave>", lambda e: btn_exit.configure(style='Accent.TButton'))

    def bind_traces(self):
        for var in self.vars.values():
            var.trace_add("write", lambda *_: self.update_formulas())

    def update_formulas(self):
        try:
            Ex = parse_scientific(self.vars['Ex'].get(), 'Ex')
            Ey = parse_scientific(self.vars['Ey'].get(), ' ')
            Ez = parse_scientific(self.vars['Ez'].get(), ' ')
            Bx = parse_scientific(self.vars['Bx'].get(), ' ')
            By = parse_scientific(self.vars['By'].get(), ' ')
            Bz = parse_scientific(self.vars['Bz'].get(), ' ')
            Vx = parse_scientific(self.vars['Vx'].get(), ' ')
            Vy = parse_scientific(self.vars['Vy'].get(), ' ')
            Vz = parse_scientific(self.vars['Vz'].get(), ' ')
            q = parse_scientific(self.vars['q'].get(), ' ')
            m = parse_scientific(self.vars['m'].get(), ' ')

            E = np.sqrt(Ex**2 + Ey**2 + Ez**2)
            B = np.sqrt(Bx**2 + By**2 + Bz**2)
            V = np.sqrt(Vx**2 + Vy**2 + Vz**2)

            omega_e = (q / m) * (E / c) * a if B == 0 else 0
            omega_b = (q / m) * B * (1 / a) if B != 0 else 0

            # Use x10^ formatting for results
            self.formula_labels['E'].config(text=f"E = sqrt(Ex² + Ey² + Ez²) = {format_x10(E)} V/m")
            self.formula_labels['B'].config(text=f"B = sqrt(Bx² + By² + Bz²) = {format_x10(B)} T")
            self.formula_labels['V'].config(text=f"V = sqrt(Vx² + Vy² + Vz²) = {format_x10(V)} m/s")
            self.formula_labels['omega_e'].config(text=f"ω = (q/m)*(E/c)*a = {format_x10(omega_e)} rad/s")
            self.formula_labels['omega_b'].config(text=f"ω = (q/m)*B*(1/a) = {format_x10(omega_b)} rad/s")

        except Exception:
            pass

    def run_simulation(self):
        try:
            values = {}
            for label, key, unit, hint, minval, maxval in self.fields:
                val = parse_scientific(self.vars[key].get(), key)
                if not (minval <= val <= maxval):
                    raise ValueError(f"{label} must be between {minval:.1e} and {maxval:.1e}.")
                values[key] = val

            q, m = values['q'], values['m']
            B = np.array([values['Bx'], values['By'], values['Bz']])
            E = np.array([values['Ex'], values['Ey'], values['Ez']])
            v0 = np.array([values['Vx'], values['Vy'], values['Vz']])
            r0 = np.array([0.0, 0.0, 0.0])

            def equations(t, y):
                r = y[:3]
                v = y[3:]
                dvdt = (q/m) * (E + np.cross(v, B))
                drdt = v
                return np.concatenate([drdt, dvdt])

            y0 = np.concatenate([r0, v0])
            t_span = (0, 1e-7)
            t_eval = np.linspace(*t_span, 1000)
            sol = solve_ivp(equations, t_span, y0, t_eval=t_eval)

            if not sol.success:
                messagebox.showerror("Simulation Error", "Numerical solver failed.")
                return

            trajectory = sol.y[:3].T

            anim_win = tk.Toplevel(self.root)
            anim_win.attributes("-fullscreen", True)
            anim_win.title("Simulation Animation")

            fig = plt.figure(figsize=(10, 8))
            ax = fig.add_subplot(111, projection='3d')
            ax.set_xlim([-0.01, 0.01])
            ax.set_ylim([-0.01, 0.01])
            ax.set_zlim([-0.01, 0.01])
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.set_zlabel('Z')
            ax.set_title('Charged Particle Trajectory')

            line, = ax.plot([], [], [], lw=2, linestyle=':')#################################
            point, = ax.plot([], [], [], 'ro')
            paused = [False]

            def init():
                line.set_data([], [])
                line.set_3d_properties([])
                point.set_data([], [])
                point.set_3d_properties([])
                return line, point

            def update(frame):
                if paused[0]: return line, point
                x, y, z = trajectory[:frame+1].T
                line.set_data(x, y)
                line.set_3d_properties(z)
                point.set_data(x[-1:], y[-1:])
                point.set_3d_properties(z[-1:])
                return line, point

            ani = FuncAnimation(fig, update, frames=len(trajectory), init_func=init, interval=10, blit=True)

            # --- Set axis limits to fit the whole trajectory ---
            def set_autofit():
                margin = 0.05  # 5% margin
                x, y, z = trajectory[:,0], trajectory[:,1], trajectory[:,2]
                def lims(arr):
                    minv, maxv = np.min(arr), np.max(arr)
                    rng = maxv - minv
                    if rng == 0:  # Avoid zero range
                        return (minv-1e-3, maxv+1e-3)
                    return (minv - margin*rng, maxv + margin*rng)
                ax.set_xlim3d(lims(x))
                ax.set_ylim3d(lims(y))
                ax.set_zlim3d(lims(z))
                fig.canvas.draw_idle()

            # Call autofit after animation is created
            set_autofit()

            # --- Split animation window into left (3D) and right (graph) frames ---
            main_frame = tk.Frame(anim_win)
            main_frame.pack(fill=tk.BOTH, expand=True)
            left_panel = tk.Frame(main_frame)
            right_panel = tk.Frame(main_frame)
            left_panel.pack(side="left", fill=tk.BOTH, expand=True)
            right_panel.pack(side="right", fill=tk.BOTH, expand=True)

            # Place 3D animation in left panel
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            canvas = FigureCanvasTkAgg(fig, master=left_panel)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

            # --- Prepare right panel for speed/energy graph ---
            graph_canvas = [None]  # Mutable holder for the graph canvas
            def plot_speed_energy():
                v = sol.y[3:6].T
                speed = np.linalg.norm(v, axis=1)
                t_vals = sol.t
                kinetic_energy = 0.5 * values['m'] * speed**2
                # Clear previous graph if exists
                if graph_canvas[0] is not None:
                    graph_canvas[0].get_tk_widget().destroy()
                import matplotlib
                from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
                fig2, ax2 = plt.subplots(figsize=(6,5))
                ax2.plot(t_vals, speed, label='Speed (m/s)')
                ax2.set_xlabel('Time (s)')
                ax2.set_ylabel('Speed (m/s)', color='b')
                ax2.tick_params(axis='y', labelcolor='b')
                ax2.grid(True)
                ax2b = ax2.twinx()
                ax2b.plot(t_vals, kinetic_energy, color='r', label='Kinetic Energy (J)')
                ax2b.set_ylabel('Kinetic Energy (J)', color='r')
                ax2b.tick_params(axis='y', labelcolor='r')
                fig2.suptitle('Speed and Kinetic Energy vs Time')
                fig2.tight_layout()
                # Embed the plot in the right panel
                graph_canvas[0] = FigureCanvasTkAgg(fig2, master=right_panel)
                graph_canvas[0].draw()
                graph_canvas[0].get_tk_widget().pack(fill=tk.BOTH, expand=True)
                # Add the navigation toolbar for zoom/pan
                toolbar = NavigationToolbar2Tk(graph_canvas[0], right_panel)
                toolbar.update()
                toolbar.pack(side=tk.BOTTOM, fill=tk.X)

            # Show the graph by default
            plot_speed_energy()

            # --- Control frame at the bottom ---
            control_frame = tk.Frame(anim_win, bg="white")
            control_frame.pack(fill="x")

            def toggle_pause():
                paused[0] = not paused[0]
                btn_pause.config(text="Resume" if paused[0] else "Pause")

            def reset_anim():
                ani.event_source.stop()
                anim_win.destroy()
                self.run_simulation()

            # --- Save trajectory data to Excel when button is clicked ---
            def save_excel():
                try:
                    base_dir = os.path.dirname(os.path.abspath(__file__))
                    data_dir = os.path.join(base_dir, 'data')
                    os.makedirs(data_dir, exist_ok=True)
                    excel_filename = f'trajectory_{int(time.time())}.xlsx'
                    excel_path = os.path.join(data_dir, excel_filename)
                    velocities = sol.y[3:6].T
                    t_vals = sol.t
                    data = np.hstack([trajectory, velocities, t_vals[:, None]])
                    headers = ['x', 'y', 'z', 'vx', 'vy', 'vz', 't']
                    df = pd.DataFrame(data, columns=headers)
                    df.to_excel(excel_path, index=False)
                    messagebox.showinfo("Export Excel", f"Trajectory data saved to Excel file:\n{excel_path}")
                    anim_win.focus_force()  # Ensure animation window regains focus
                except Exception as e:
                    messagebox.showerror("Export Excel Error", f"Could not save Excel file:\n{e}")
                    anim_win.focus_force()  # Also regain focus on error

            # --- Add zoom/fit/export/save buttons ---
            tk.Button(control_frame, text="Auto-Fit", command=set_autofit, bg="lightgray", font=("Arial", 12), width=10).pack(side="left", padx=10)
            tk.Button(control_frame, text="Save Data", command=save_excel, bg="lightgray", font=("Arial", 12), width=12).pack(side="left", padx=10)
            tk.Button(control_frame, text="Reset", command=reset_anim, bg="orange", font=("Arial", 12), width=10).pack(side="left", padx=10)
            tk.Button(control_frame, text="Exit", command=anim_win.destroy, bg="tomato", font=("Arial", 12), width=10).pack(side="right", padx=10)

        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{e}")

if __name__ == '__main__':
    root = tk.Tk()
    app = SimulatorApp(root)
    root.mainloop()
