# ui.py
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import config

ctk.set_appearance_mode(config.APPEARANCE_MODE)
ctk.set_default_color_theme(config.THEME_COLOR)

class TrafficDashboard(ctk.CTk):
    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.title(config.WINDOW_TITLE)
        self.geometry(config.WINDOW_GEOMETRY)
        
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_views()
        self.draw_static_background()
        self.update_loop()

    def build_views(self):
        self.sim_frame = ctk.CTkFrame(self)
        self.sim_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(self.sim_frame, text="Simulation of Traffic Light System", font=("Inter", 18, "bold")).pack(pady=10)
        self.canvas = ctk.CTkCanvas(self.sim_frame, bg=config.COLORS["bg"], highlightthickness=0, width=config.SIM_WIDTH, height=config.SIM_HEIGHT)
        self.canvas.pack(expand=True, padx=10, pady=10)
        
        self.right_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        self.control_frame = ctk.CTkFrame(self.right_frame)
        self.control_frame.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(self.control_frame, text="Control Center", font=("Inter", 18, "bold")).pack(pady=10)
        
        self.slider_label = ctk.CTkLabel(self.control_frame, text="Green Light Duration: 10s")
        self.slider_label.pack(anchor="w", padx=20)
        self.green_slider = ctk.CTkSlider(self.control_frame, from_=5, to=20, number_of_steps=15, command=lambda v: self.slider_label.configure(text=f"Green Light Duration: {int(v)}s"))
        self.green_slider.set(10)
        self.green_slider.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(self.control_frame, text="Turn Behavior").pack(anchor="w", padx=20)
        self.turn_menu = ctk.CTkOptionMenu(self.control_frame, values=["All Turns", "Straight Only"])
        self.turn_menu.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkLabel(self.control_frame, text="Traffic Scenario").pack(anchor="w", padx=20)
        self.scenario_menu = ctk.CTkOptionMenu(self.control_frame, values=["Low Traffic", "Rush Hour"])
        self.scenario_menu.pack(fill="x", padx=20, pady=(0, 20))
        
        self.run_btn = ctk.CTkButton(self.control_frame, text="START LIVE SIMULATION", fg_color="#28a745", hover_color="#218838", command=self.toggle_simulation)
        self.run_btn.pack(pady=(20, 10), padx=20, fill="x")
        
        self.export_btn = ctk.CTkButton(self.control_frame, text="EXPORT DATA (CSV)", fg_color="#17a2b8", hover_color="#138496", command=self.engine.export_data)
        self.export_btn.pack(pady=(0, 20), padx=20, fill="x")

        self.data_frame = ctk.CTkFrame(self.right_frame)
        self.data_frame.pack(expand=True, fill="both")
        ctk.CTkLabel(self.data_frame, text="Live Analytics", font=("Inter", 18, "bold")).pack(pady=10)
        
        # FIX: Updated label to include Flow (Throughput)
        self.metrics_label = ctk.CTkLabel(self.data_frame, text="Time: 00:00 | Cars: 0 | Avg Wait: 0.0s | Flow: 0 /min", font=("Inter", 15, "bold"), text_color="#00ffcc")
        self.metrics_label.pack(pady=5)
        self.graph_frame = ctk.CTkFrame(self.data_frame, fg_color="transparent")
        self.graph_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        self.fig = Figure(figsize=(5, 3), dpi=100, facecolor=config.COLORS["bg"])
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(config.COLORS["bg"])
        self.ax.tick_params(colors="white")
        for spine in self.ax.spines.values(): spine.set_color('white')
        self.ax.xaxis.label.set_color('white')
        self.ax.yaxis.label.set_color('white')
        self.graph_canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.graph_canvas.get_tk_widget().pack(expand=True, fill="both")

    def toggle_simulation(self):
        if self.engine.is_running:
            self.engine.is_running = False
            self.run_btn.configure(text="START LIVE SIMULATION", fg_color="#28a745", hover_color="#218838")
        else:
            self.engine.reset(int(self.green_slider.get()), self.scenario_menu.get())
            self.run_btn.configure(text="STOP SIMULATION", fg_color="#dc3545", hover_color="#c82333")

    def draw_static_background(self):
        cx, cy = config.CX, config.CY
        road_w = 70
        ext_w = 3000
        ext_h = 3000

        self.canvas.create_rectangle(-ext_w, cy - road_w, ext_w, cy + road_w, fill=config.COLORS["road"], outline="")
        self.canvas.create_rectangle(cx - road_w, -ext_h, cx + road_w, ext_h, fill=config.COLORS["road"], outline="")
        
        self.canvas.create_line(-ext_w, cy, cx - road_w, cy, fill=config.COLORS["center_line"], width=3)
        self.canvas.create_line(cx + road_w, cy, ext_w, cy, fill=config.COLORS["center_line"], width=3)
        self.canvas.create_line(cx, -ext_h, cx, cy - road_w, fill=config.COLORS["center_line"], width=3)
        self.canvas.create_line(cx, cy + road_w, cx, ext_h, fill=config.COLORS["center_line"], width=3)

        lane_div = 30
        self.canvas.create_line(-ext_w, cy - lane_div, cx - road_w, cy - lane_div, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))
        self.canvas.create_line(-ext_w, cy + lane_div, cx - road_w, cy + lane_div, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))
        self.canvas.create_line(cx + road_w, cy - lane_div, ext_w, cy - lane_div, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))
        self.canvas.create_line(cx + road_w, cy + lane_div, ext_w, cy + lane_div, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))
        
        self.canvas.create_line(cx - lane_div, -ext_h, cx - lane_div, cy - road_w, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))
        self.canvas.create_line(cx + lane_div, -ext_h, cx + lane_div, cy - road_w, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))
        self.canvas.create_line(cx - lane_div, cy + road_w, cx - lane_div, ext_h, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))
        self.canvas.create_line(cx + lane_div, cy + road_w, cx + lane_div, ext_h, fill=config.COLORS["lane_line"], width=2, dash=(15, 15))

        # Stop lines
        self.canvas.create_line(cx - config.STOP_LINE_OFFSET, cy, cx - config.STOP_LINE_OFFSET, cy + road_w, fill=config.COLORS["stop_line"], width=4) 
        self.canvas.create_line(cx + config.STOP_LINE_OFFSET, cy - road_w, cx + config.STOP_LINE_OFFSET, cy, fill=config.COLORS["stop_line"], width=4) 
        self.canvas.create_line(cx - road_w, cy - config.STOP_LINE_OFFSET, cx, cy - config.STOP_LINE_OFFSET, fill=config.COLORS["stop_line"], width=4) 
        self.canvas.create_line(cx, cy + config.STOP_LINE_OFFSET, cx + road_w, cy + config.STOP_LINE_OFFSET, fill=config.COLORS["stop_line"], width=4) 

    def render_dynamic_elements(self):
        self.canvas.delete("dynamic")
        cx, cy = config.CX, config.CY
        
        for lane_key, data in self.engine.lanes.items():
            for car in data["cars"]:
                coords = car.get_polygon()
                self.canvas.create_polygon(coords, fill=car.color, outline="black", tags="dynamic")

        font = ("Courier", 14, "bold")
        t_val = self.engine.lights["timer"]

        self.canvas.create_oval(cx - 95, cy + 75, cx - 75, cy + 95, fill=config.COLORS.get(f"{self.engine.lights['W_to_E']}_light"), tags="dynamic")
        self.canvas.create_text(cx - 85, cy + 110, text=str(t_val), fill=config.COLORS["timer_text"], font=font, tags="dynamic")

        self.canvas.create_oval(cx + 75, cy - 95, cx + 95, cy - 75, fill=config.COLORS.get(f"{self.engine.lights['E_to_W']}_light"), tags="dynamic")
        self.canvas.create_text(cx + 85, cy - 110, text=str(t_val), fill=config.COLORS["timer_text"], font=font, tags="dynamic")

        self.canvas.create_oval(cx - 95, cy - 95, cx - 75, cy - 75, fill=config.COLORS.get(f"{self.engine.lights['N_to_S']}_light"), tags="dynamic")
        self.canvas.create_text(cx - 85, cy - 110, text=str(t_val), fill=config.COLORS["timer_text"], font=font, tags="dynamic")

        self.canvas.create_oval(cx + 75, cy + 75, cx + 95, cy + 95, fill=config.COLORS.get(f"{self.engine.lights['S_to_N']}_light"), tags="dynamic")
        self.canvas.create_text(cx + 85, cy + 110, text=str(t_val), fill=config.COLORS["timer_text"], font=font, tags="dynamic")


    def update_analytics(self):
        elapsed = self.engine.tick_count // config.TICKS_PER_SEC
        avg_wait = sum(self.engine.wait_times) / len(self.engine.wait_times) if self.engine.wait_times else 0
        
        # FIX: Calculate exact Flow Rate (Throughput)
        throughput = int((self.engine.total_cars / elapsed) * 60) if elapsed > 0 else 0
        
        self.metrics_label.configure(text=f"Time: {elapsed//60:02d}:{elapsed%60:02d} | Cars: {self.engine.total_cars} | Avg Wait: {avg_wait:.1f}s | Flow: {throughput} /min")
        
        self.ax.clear()
        self.ax.plot(self.engine.queue_history, color="#00ffcc", linewidth=2)
        self.ax.set_title("Live Multi-Lane Queue Load")
        self.graph_canvas.draw()

    def update_loop(self):
        self.engine.turn_mode = self.turn_menu.get()
        
        if self.engine.is_running:
            self.engine.tick()
            self.render_dynamic_elements()
            if self.engine.tick_count % config.TICKS_PER_SEC == 0:
                self.update_analytics()
        self.after(config.TICK_RATE_MS, self.update_loop)