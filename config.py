WINDOW_TITLE = "Simulation of Traffic Light System"
WINDOW_GEOMETRY = "1200x800"
THEME_COLOR = "blue"
APPEARANCE_MODE = "dark"

SIM_WIDTH = 1000
SIM_HEIGHT = 1000
CX = SIM_WIDTH // 2
CY = SIM_HEIGHT // 2

TICK_RATE_MS = 50          
TICKS_PER_SEC = 1000 // TICK_RATE_MS
CAR_SPEED = 5
CAR_LENGTH = 24
CAR_WIDTH = 14
SAFE_DISTANCE = 8
STOP_LINE_OFFSET = 70      

COLORS = {
    "bg": "#1e1e1e",
    "road": "#333333",
    "center_line": "#ffcc00",  
    "lane_line": "#aaaaaa",    
    "stop_line": "white",
    "green_light": "#00ff00",
    "yellow_light": "#ffff00",
    "red_light": "#ff0000",
    "off_light": "#111111",
    "timer_text": "#ff3300"
}

INTENT_COLORS = {
    "straight": "#00ccff", 
    "left": "#ff6600",     
    "right": "#00ff00"     
}

LANE_OFFSETS = {
    "W_to_E_inner": CY + 18,
    "W_to_E_outer": CY + 43,
    "E_to_W_inner": CY - 18,
    "E_to_W_outer": CY - 43,
    "N_to_S_inner": CX - 18,
    "N_to_S_outer": CX - 43,
    "S_to_N_inner": CX + 18,
    "S_to_N_outer": CX + 43
}

TARGET_LANES = {
    "W_to_E": {"left": "S_to_N_inner", "right": "N_to_S_outer", "straight": "W_to_E"},
    "E_to_W": {"left": "N_to_S_inner", "right": "S_to_N_outer", "straight": "E_to_W"},
    "N_to_S": {"left": "W_to_E_inner", "right": "E_to_W_outer", "straight": "N_to_S"},
    "S_to_N": {"left": "E_to_W_inner", "right": "W_to_E_outer", "straight": "S_to_N"}
}