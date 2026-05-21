import random
import math
import config
import csv
from datetime import datetime
from models import Car

class SimulationEngine:
    def __init__(self):
        self.is_running = False
        self.tick_count = 0
        self.phase = 0 
        self.light_timer = 0
        self.green_duration = 10
        self.scenario = "Low Traffic"
        self.turn_mode = "All Turns"
        
        self.queue_history = []
        self.wait_times = []
        self.total_cars = 0

        self.lanes = {}
        for prefix, axis, stop_dir in [("W_to_E", "x", -1), ("E_to_W", "x", 1), ("N_to_S", "y", -1), ("S_to_N", "y", 1)]:
            stop_line = config.CX + (config.STOP_LINE_OFFSET * stop_dir) if axis == "x" else config.CY + (config.STOP_LINE_OFFSET * stop_dir)
            self.lanes[f"{prefix}_inner"] = {"cars": [], "axis": axis, "stop": stop_line}
            self.lanes[f"{prefix}_outer"] = {"cars": [], "axis": axis, "stop": stop_line}
            
        self.current_queue_size = 0
        self.lights = {"W_to_E": "red", "E_to_W": "red", "N_to_S": "red", "S_to_N": "red", "timer": 0}

    def reset(self, green_duration, scenario):
        self.is_running = True
        self.tick_count = 0
        self.phase = 0
        self.green_duration = green_duration
        self.scenario = scenario
        self.light_timer = self.green_duration * config.TICKS_PER_SEC
        self.queue_history.clear()
        self.wait_times.clear()
        self.total_cars = 0
        for lane in self.lanes.values(): lane["cars"].clear()

    def tick(self):
        if not self.is_running: return
        self.tick_count += 1
        self.current_queue_size = 0
        self.update_lights()
        self.spawn_cars()
        self.update_physics()
        self.cleanup_cars()
        if self.tick_count % config.TICKS_PER_SEC == 0:
            self.queue_history.append(self.current_queue_size)

    def update_lights(self):
        self.light_timer -= 1
        if self.light_timer <= 0:
            self.phase = (self.phase + 1) % 8
            durations = [self.green_duration, 2, self.green_duration, 2, self.green_duration, 2, self.green_duration, 2]
            self.light_timer = durations[self.phase] * config.TICKS_PER_SEC

        timer_seconds = math.ceil(self.light_timer / config.TICKS_PER_SEC)
        
        for k in ["W_to_E", "E_to_W", "N_to_S", "S_to_N"]: self.lights[k] = "red"
        
        is_blinking = timer_seconds <= 3 and self.phase in [0, 2, 4, 6] and (self.tick_count % 10) < 5
        state_color = "off" if is_blinking else "green"

        if self.phase == 0: self.lights["W_to_E"] = state_color
        elif self.phase == 1: self.lights["W_to_E"] = "yellow"
        elif self.phase == 2: self.lights["E_to_W"] = state_color
        elif self.phase == 3: self.lights["E_to_W"] = "yellow"
        elif self.phase == 4: self.lights["N_to_S"] = state_color
        elif self.phase == 5: self.lights["N_to_S"] = "yellow"
        elif self.phase == 6: self.lights["S_to_N"] = state_color
        elif self.phase == 7: self.lights["S_to_N"] = "yellow"
        
        self.lights["timer"] = timer_seconds

    def spawn_cars(self):
        spawn_chance = 0.08 if self.scenario == "Rush Hour" else 0.015
        for prefix in ["W_to_E", "E_to_W", "N_to_S", "S_to_N"]:
            if random.random() < spawn_chance:
                new_car = Car(prefix, self.turn_mode)
                lane_cars = self.lanes[new_car.lane_key]["cars"]
                can_spawn = True
                if lane_cars and abs(lane_cars[-1].back_bumper - new_car.front_bumper) < config.CAR_LENGTH + config.SAFE_DISTANCE:
                    can_spawn = False
                if can_spawn: lane_cars.append(new_car)

    def update_physics(self):
        transfers = [] 
        
        for lane_key, data in self.lanes.items():
            for i, car in enumerate(data["cars"]):
                can_move = True
                f_bump = car.front_bumper
                stop_line = data["stop"]
                
                light = self.lights[car.route_prefix]
                active_light = "green" if light == "off" else light 
                
                if car.state == "approaching":
                    if active_light in ["red", "yellow"]:
                        if car.direction == 1:
                            if f_bump <= stop_line and (f_bump + config.CAR_SPEED) >= stop_line:
                                if car.axis == 'x': car.x = stop_line - (config.CAR_LENGTH / 2)
                                else: car.y = stop_line - (config.CAR_LENGTH / 2)
                                can_move = False
                            elif f_bump == stop_line:
                                can_move = False
                        else:
                            if f_bump >= stop_line and (f_bump - config.CAR_SPEED) <= stop_line:
                                if car.axis == 'x': car.x = stop_line + (config.CAR_LENGTH / 2)
                                else: car.y = stop_line + (config.CAR_LENGTH / 2)
                                can_move = False
                            elif f_bump == stop_line:
                                can_move = False

                if i > 0:
                    car_ahead = data["cars"][i-1]
                    if car.direction == 1 and f_bump + config.SAFE_DISTANCE >= car_ahead.back_bumper: can_move = False
                    if car.direction == -1 and f_bump - config.SAFE_DISTANCE <= car_ahead.back_bumper: can_move = False

                if can_move:
                    if car.state == "approaching" and car.intent != "straight":
                        target_key = config.TARGET_LANES[car.route_prefix][car.intent]
                        intersect_pt = config.LANE_OFFSETS[target_key]
                        dist_to_intersect = (intersect_pt - car.x) * car.direction if car.axis == 'x' else (intersect_pt - car.y) * car.direction
                        
                        R = 25 if car.intent == "right" else 61
                        
                        if dist_to_intersect <= R:
                            car.state = "turning"
                            car.target_angle = car.angle + (90 if car.intent == "right" else -90)
                            arc_length = (math.pi * R) / 2
                            ticks_for_turn = arc_length / config.CAR_SPEED
                            car.turn_rate = 90 / ticks_for_turn if ticks_for_turn > 0 else 90

                    if car.state == "turning":
                        car.angle += car.turn_rate if car.intent == "right" else -car.turn_rate
                            
                        rad = math.radians(car.angle)
                        car.x += config.CAR_SPEED * math.cos(rad)
                        car.y += config.CAR_SPEED * math.sin(rad)
                        
                        if abs(car.angle - car.target_angle) <= car.turn_rate:
                            car.angle = car.target_angle % 360
                            car.state = "exiting"
                            car.axis = 'y' if car.axis == 'x' else 'x'
                            rad = math.radians(car.angle)
                            car.direction = int(round(math.cos(rad))) if round(math.cos(rad)) != 0 else int(round(math.sin(rad)))
                            
                            target_key = config.TARGET_LANES[car.route_prefix][car.intent]
                            target_offset = config.LANE_OFFSETS[target_key]
                            if car.axis == 'y': car.x = target_offset
                            else: car.y = target_offset
                            
                            transfers.append((lane_key, car, target_key))
                    else: 
                        if car.axis == 'x': car.x += config.CAR_SPEED * car.direction
                        else: car.y += config.CAR_SPEED * car.direction
                else:
                    car.wait_ticks += 1
                
                # 1. FIX: Smooth Queue Graph Logic
                if car.state == "approaching" and car.wait_ticks > 0:
                    self.current_queue_size += 1

                # 2. FIX: Early Analytics Recording (Stopwatch stops when crossing the line)
                if not hasattr(car, 'analytics_recorded'):
                    passed_line = False
                    if car.axis == 'x':
                        if (car.direction == 1 and car.x > stop_line) or (car.direction == -1 and car.x < stop_line): passed_line = True
                    else:
                        if (car.direction == 1 and car.y > stop_line) or (car.direction == -1 and car.y < stop_line): passed_line = True
                        
                    if car.state != "approaching" or passed_line:
                        car.analytics_recorded = True
                        self.total_cars += 1
                        if car.wait_ticks > 0: 
                            self.wait_times.append(car.wait_ticks / float(config.TICKS_PER_SEC))

        for old_lane, car, new_lane in transfers:
            if car in self.lanes[old_lane]["cars"]:
                self.lanes[old_lane]["cars"].remove(car)
                self.lanes[new_lane]["cars"].append(car)
                
        for lane_key, data in self.lanes.items():
            if data["axis"] == "x":
                data["cars"].sort(key=lambda c: c.x * c.direction, reverse=True)
            else:
                data["cars"].sort(key=lambda c: c.y * c.direction, reverse=True)

    def cleanup_cars(self):
        for lane_key, data in self.lanes.items():
            cars = data["cars"]
            if cars:
                first = cars[0]
                limit_x = config.SIM_WIDTH + 200 if first.direction == 1 else -200
                limit_y = config.SIM_HEIGHT + 200 if first.direction == 1 else -200
                
                is_out = False
                if first.axis == 'x':
                    if (first.direction == 1 and first.x > limit_x) or (first.direction == -1 and first.x < limit_x): is_out = True
                else:
                    if (first.direction == 1 and first.y > limit_y) or (first.direction == -1 and first.y < limit_y): is_out = True
                    
                if is_out:
                    cars.pop(0) # Analytics already recorded when they crossed the line

    def export_data(self):
        if self.total_cars == 0 and not self.queue_history:
            print("No data to export yet. Run the simulation first.")
            return
            
        filename = f"intersection_data_{datetime.now().strftime('%H%M%S')}.csv"
        try:
            with open(filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Scenario", self.scenario])
                writer.writerow(["Green Light Duration (s)", self.green_duration])
                writer.writerow(["Total Cars Processed", self.total_cars])
                
                elapsed = self.tick_count // config.TICKS_PER_SEC
                throughput = int((self.total_cars / elapsed) * 60) if elapsed > 0 else 0
                writer.writerow(["Throughput (Cars/Min)", throughput])
                
                avg_wait = sum(self.wait_times) / len(self.wait_times) if self.wait_times else 0
                writer.writerow(["Average Wait Time (s)", f"{avg_wait:.2f}"])
                writer.writerow([])
                
                writer.writerow(["Time (Seconds)", "Total Cars in Queue"])
                for i, queue_len in enumerate(self.queue_history):
                    writer.writerow([i + 1, queue_len])
            print(f"Data successfully exported to {filename}")
        except Exception as e:
            print(f"Failed to export data: {e}")