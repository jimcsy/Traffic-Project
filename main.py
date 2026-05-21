from engine import SimulationEngine
from ui import TrafficDashboard

if __name__ == "__main__":
    engine = SimulationEngine()
    app = TrafficDashboard(engine)
    app.mainloop()