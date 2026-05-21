import random
import math
import config

class Car:
    def __init__(self, route_prefix, turn_mode):
        self.route_prefix = route_prefix 
        self.wait_ticks = 0

        # Apply UI Toggle Logic
        if turn_mode == "Straight Only":
            self.intent = "straight"
        else:
            self.intent = random.choices(["straight", "left", "right"], weights=[0.5, 0.25, 0.25])[0]
            
        self.color = config.INTENT_COLORS[self.intent]

        # Sort cars into the correct lanes based on intent
        if self.intent == "left":
            self.lane_type = "inner"
        elif self.intent == "right":
            self.lane_type = "outer"
        else:
            self.lane_type = random.choice(["inner", "outer"])

        self.lane_key = f"{route_prefix}_{self.lane_type}"
        
        # Set initial X, Y, and rotation angle
        offset = config.LANE_OFFSETS[self.lane_key]
        if route_prefix == "W_to_E":
            self.x, self.y, self.angle = 0, offset, 0
            self.direction, self.axis = 1, 'x'
        elif route_prefix == "E_to_W":
            self.x, self.y, self.angle = config.SIM_WIDTH, offset, 180
            self.direction, self.axis = -1, 'x'
        elif route_prefix == "N_to_S":
            self.x, self.y, self.angle = offset, 0, 90
            self.direction, self.axis = 1, 'y'
        elif route_prefix == "S_to_N":
            self.x, self.y, self.angle = offset, config.SIM_HEIGHT, 270
            self.direction, self.axis = -1, 'y'

        self.state = "approaching"
        self.target_angle = self.angle

    @property
    def front_bumper(self):
        if self.axis == 'x': return self.x + (config.CAR_LENGTH / 2) * self.direction
        else: return self.y + (config.CAR_LENGTH / 2) * self.direction

    @property
    def back_bumper(self):
        if self.axis == 'x': return self.x - (config.CAR_LENGTH / 2) * self.direction
        else: return self.y - (config.CAR_LENGTH / 2) * self.direction

    def get_polygon(self):
        rad = math.radians(self.angle)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        hw, hl = config.CAR_WIDTH / 2, config.CAR_LENGTH / 2
        
        corners = [(hl, -hw), (hl, hw), (-hl, hw), (-hl, -hw)]
        rotated = []
        for cx, cy in corners:
            rx = self.x + (cx * cos_a - cy * sin_a)
            ry = self.y + (cx * sin_a + cy * cos_a)
            rotated.extend([rx, ry])
        return rotated