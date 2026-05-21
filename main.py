import customtkinter as ctk
import random
import math
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class TrafficDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Smart Intersection Simulator (PH Edition)")
        self.geometry("1200x800")
        
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Simulation Variables
        self.is_running = False
        self.cars_rt = [] 
        self.cars_lt = [] 
        self.cars_dn = [] 
        self.cars_up = [] 
        
        self.phase = 0    
        self.light_timer = 0
        
        # Analytics Variables
        self.queue_history = []
        self.wait_times = []
        self.total_cars = 0
        self.tick_count = 0

        self.build_simulation_view()
        self.build_control_panel()
        self.init_graph()

    def build_simulation_view(self):
        self.sim_frame = ctk.CTkFrame(self)
        self.sim_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.sim_label = ctk.CTkLabel(self.sim_frame, text="Live Intersection (PH Localized)", font=("Inter", 18, "bold"))
        self.sim_label.pack(pady=10)
        
        self.canvas = ctk.CTkCanvas(self.sim_frame, bg="#1e1e1e", highlightthickness=0)
        self.canvas.pack(expand=True, fill="both", padx=10, pady=10)
        self.canvas.update()

    def build_control_panel(self):
        self.right_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        self.control_frame = ctk.CTkFrame(self.right_frame)
        self.control_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(self.control_frame, text="Control Center", font=("Inter", 18, "bold")).pack(pady=10)
        
        self.slider_label = ctk.CTkLabel(self.control_frame, text="Green Light Duration: 10s")
        self.slider_label.pack(anchor="w", padx=20)
        
        self.green_slider = ctk.CTkSlider(self.control_frame, from_=5, to=20, number_of_steps=15, command=self.update_slider_label) 
        self.green_slider.set(10)
        self.green_slider.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(self.control_frame, text="Traffic Scenario").pack(anchor="w", padx=20)
        self.scenario_menu = ctk.CTkOptionMenu(self.control_frame, values=["Low Traffic", "Rush Hour"])
        self.scenario_menu.pack(fill="x", padx=20, pady=(0, 20))
        
        self.run_btn = ctk.CTkButton(self.control_frame, text="START LIVE SIMULATION", 
                                     fg_color="#28a745", hover_color="#218838",
                                     command=self.toggle_simulation)
        self.run_btn.pack(pady=20, padx=20, fill="x")

        self.data_frame = ctk.CTkFrame(self.right_frame)
        self.data_frame.pack(expand=True, fill="both")
        ctk.CTkLabel(self.data_frame, text="Live Analytics", font=("Inter", 18, "bold")).pack(pady=10)
        
        self.metrics_label = ctk.CTkLabel(self.data_frame, text="Time: 00:00 | Cars: 0 | Avg Wait: 0.0s", font=("Inter", 15, "bold"), text_color="#00ffcc")
        self.metrics_label.pack(pady=5)
        
        self.graph_frame = ctk.CTkFrame(self.data_frame, fg_color="transparent")
        self.graph_frame.pack(expand=True, fill="both", padx=10, pady=10)

    def update_slider_label(self, value):
        self.slider_label.configure(text=f"Green Light Duration: {int(value)}s")

    def init_graph(self):
        self.fig = Figure(figsize=(5, 3), dpi=100, facecolor="#2b2b2b")
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor("#2b2b2b")
        self.ax.tick_params(colors="white")
        for spine in self.ax.spines.values(): spine.set_color('white')
        self.ax.xaxis.label.set_color('white')
        self.ax.yaxis.label.set_color('white')
        
        self.graph_canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.graph_canvas.get_tk_widget().pack(expand=True, fill="both")

    def toggle_simulation(self):
        if self.is_running:
            self.is_running = False
            self.run_btn.configure(text="START LIVE SIMULATION", fg_color="#28a745", hover_color="#218838")
        else:
            self.is_running = True
            self.run_btn.configure(text="STOP SIMULATION", fg_color="#dc3545", hover_color="#c82333")
            self.cars_rt.clear(); self.cars_lt.clear()
            self.cars_dn.clear(); self.cars_up.clear()
            self.queue_history.clear()
            self.wait_times.clear()
            self.total_cars = 0
            self.phase = 0
            self.tick_count = 0 
            self.light_timer = int(self.green_slider.get()) * 20
            self.game_loop()

    def game_loop(self):
        if not self.is_running: return

        self.tick_count += 1
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        if height < 10: height = 600
        cx, cy = width // 2, height // 2

        # 1. Light Logic
        self.light_timer -= 1
        current_green_time = int(self.green_slider.get())
        
        if self.light_timer <= 0:
            self.phase = (self.phase + 1) % 4
            self.light_timer = (current_green_time if self.phase in [0, 2] else 2) * 20

        timer_seconds = math.ceil(self.light_timer / 20.0)
        is_blinking = timer_seconds <= 3 and self.phase in [0, 2] and (self.tick_count % 10) < 5
        
        ew_light = "green" if self.phase == 0 else ("yellow" if self.phase == 1 else "red")
        ns_light = "green" if self.phase == 2 else ("yellow" if self.phase == 3 else "red")
        
        if is_blinking and self.phase == 0: ew_light = "off"
        if is_blinking and self.phase == 2: ns_light = "off"

        ew_timer = timer_seconds if self.phase in [0, 1] else timer_seconds + (current_green_time if self.phase == 3 else 2)
        ns_timer = timer_seconds if self.phase in [2, 3] else timer_seconds + (current_green_time if self.phase == 1 else 2)

        # 2. Spawner
        spawn_chance = 0.08 if self.scenario_menu.get() == "Rush Hour" else 0.015
        
        if random.random() < spawn_chance and (not self.cars_rt or self.cars_rt[-1]['pos'] > 40):
            self.cars_rt.append({'pos': 0, 'wait_ticks': 0})
        if random.random() < spawn_chance and (not self.cars_lt or self.cars_lt[-1]['pos'] < width - 40):
            self.cars_lt.append({'pos': width, 'wait_ticks': 0})
        if random.random() < spawn_chance and (not self.cars_dn or self.cars_dn[-1]['pos'] > 40):
            self.cars_dn.append({'pos': 0, 'wait_ticks': 0})
        if random.random() < spawn_chance and (not self.cars_up or self.cars_up[-1]['pos'] < height - 40):
            self.cars_up.append({'pos': height, 'wait_ticks': 0})

        # 3. Physics & Queues (UPDATED FRONT-BUMPER LOGIC)
        current_queue = 0
        
        def process_lane(cars, direction, light, stop_line):
            nonlocal current_queue
            for i, car in enumerate(cars):
                can_move = True
                
                if direction > 0:
                    front_bumper = car['pos'] + 30
                    # Only stop if the front bumper hasn't crossed the line yet
                    if front_bumper <= stop_line and front_bumper + 5 > stop_line and light in ["red", "yellow"]:
                        car['pos'] = stop_line - 30 # Snap flush to the line
                        can_move = False
                    elif front_bumper == stop_line and light in ["red", "yellow"]:
                        can_move = False
                    # Stop if getting too close to the car ahead
                    elif i > 0 and front_bumper + 5 > cars[i-1]['pos']:
                        can_move = False
                else:
                    front_bumper = car['pos'] - 30
                    if front_bumper >= stop_line and front_bumper - 5 < stop_line and light in ["red", "yellow"]:
                        car['pos'] = stop_line + 30 # Snap flush to the line
                        can_move = False
                    elif front_bumper == stop_line and light in ["red", "yellow"]:
                        can_move = False
                    elif i > 0 and front_bumper - 5 < cars[i-1]['pos']:
                        can_move = False

                if can_move: 
                    car['pos'] += 5 * direction
                else: 
                    car['wait_ticks'] += 1
                    current_queue += 1

        process_lane(self.cars_rt, 1, "green" if ew_light == "off" else ew_light, cx - 50)
        process_lane(self.cars_lt, -1, "green" if ew_light == "off" else ew_light, cx + 50)
        process_lane(self.cars_dn, 1, "green" if ns_light == "off" else ns_light, cy - 50)
        process_lane(self.cars_up, -1, "green" if ns_light == "off" else ns_light, cy + 50)

        def cleanup_lane(cars, is_positive_dir, limit):
            if cars:
                if (is_positive_dir and cars[0]['pos'] > limit) or (not is_positive_dir and cars[0]['pos'] < limit):
                    c = cars.pop(0)
                    self.total_cars += 1
                    if c['wait_ticks'] > 0: self.wait_times.append(c['wait_ticks'] / 20.0)

        cleanup_lane(self.cars_rt, True, width)
        cleanup_lane(self.cars_lt, False, 0)
        cleanup_lane(self.cars_dn, True, height)
        cleanup_lane(self.cars_up, False, 0)

        # 4. Draw
        self.canvas.delete("all")
        
        self.canvas.create_rectangle(0, cy - 50, width, cy + 50, fill="#333333", outline="")
        self.canvas.create_rectangle(cx - 50, 0, cx + 50, height, fill="#333333", outline="")
        
        self.canvas.create_line(0, cy, cx - 50, cy, fill="#ffcc00", width=2, dash=(10, 10))
        self.canvas.create_line(cx + 50, cy, width, cy, fill="#ffcc00", width=2, dash=(10, 10))
        self.canvas.create_line(cx, 0, cx, cy - 50, fill="#ffcc00", width=2, dash=(10, 10))
        self.canvas.create_line(cx, cy + 50, cx, height, fill="#ffcc00", width=2, dash=(10, 10))
        
        self.canvas.create_line(cx - 50, cy, cx - 50, cy + 50, fill="white", width=4) 
        self.canvas.create_line(cx + 50, cy - 50, cx + 50, cy, fill="white", width=4) 
        self.canvas.create_line(cx - 50, cy - 50, cx, cy - 50, fill="white", width=4) 
        self.canvas.create_line(cx, cy + 50, cx + 50, cy + 50, fill="white", width=4) 
        
        for c in self.cars_rt: self.canvas.create_rectangle(c['pos'], cy + 5, c['pos'] + 30, cy + 45, fill="#00ccff")
        for c in self.cars_lt: self.canvas.create_rectangle(c['pos'] - 30, cy - 45, c['pos'], cy - 5, fill="#0077ff")
        for c in self.cars_dn: self.canvas.create_rectangle(cx - 45, c['pos'], cx - 5, c['pos'] + 30, fill="#ff6600")
        for c in self.cars_up: self.canvas.create_rectangle(cx + 5, c['pos'] - 30, cx + 45, c['pos'], fill="#ffaa00")

        cmap = {"green": "#00ff00", "yellow": "#ffff00", "red": "#ff0000", "off": "#111111"}
        timer_font = ("Courier", 16, "bold")
        timer_color = "#ff3300" 
        
        self.canvas.create_oval(cx - 70, cy + 10, cx - 55, cy + 25, fill=cmap[ew_light])
        self.canvas.create_text(cx - 85, cy + 18, text=str(ew_timer), fill=timer_color, font=timer_font)
        
        self.canvas.create_oval(cx + 55, cy - 25, cx + 70, cy - 10, fill=cmap[ew_light])
        self.canvas.create_text(cx + 85, cy - 18, text=str(ew_timer), fill=timer_color, font=timer_font)

        self.canvas.create_oval(cx - 25, cy - 70, cx - 10, cy - 55, fill=cmap[ns_light]) 
        self.canvas.create_text(cx - 18, cy - 85, text=str(ns_timer), fill=timer_color, font=timer_font)
        
        self.canvas.create_oval(cx + 10, cy + 55, cx + 25, cy + 70, fill=cmap[ns_light]) 
        self.canvas.create_text(cx + 18, cy + 85, text=str(ns_timer), fill=timer_color, font=timer_font)

        # 5. Graph and Timer Sync
        if self.tick_count % 20 == 0:
            self.queue_history.append(current_queue)
            
            elapsed_seconds = self.tick_count // 20
            mins = elapsed_seconds // 60
            secs = elapsed_seconds % 60
            time_str = f"{mins:02d}:{secs:02d}"
            
            avg = sum(self.wait_times) / len(self.wait_times) if self.wait_times else 0
            
            self.metrics_label.configure(text=f"Time: {time_str} | Cars: {self.total_cars} | Avg Wait: {avg:.1f}s")
            
            self.ax.clear()
            self.ax.plot(self.queue_history, color="#00ffcc", linewidth=2)
            self.ax.set_title("Live 4-Lane Queue Load")
            self.graph_canvas.draw()

        self.after(50, self.game_loop)

if __name__ == "__main__":
    app = TrafficDashboard()
    app.mainloop()