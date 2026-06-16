import threading
import time
from message_bus import bus

COLOR = "\033[34m" 
RESET = "\033[0m"


class ParkingSpace:
    def __init__(self, space_id):
        self.id = space_id
        self.status = "FREE"    
        self.led = "GREEN"  
        self.user_id = None
        self.plate = None
        self.entry_time = None

    def __repr__(self):
        return f"<Space {self.id} {self.status} led={self.led}>"


class ParkingLot:
    def __init__(self, lot_id, name, hourly_rate, total_spaces):
        self.id = lot_id
        self.name = name
        self.hourly_rate = hourly_rate
        self.spaces = {
            f"V{i:02d}": ParkingSpace(f"V{i:02d}")
            for i in range(1, total_spaces + 1)
        }
        self._lock = threading.Lock()

        bus.subscribe(f"parking.{lot_id}.book", self._on_book, name)
        bus.subscribe(f"parking.{lot_id}.car_arrived", self._on_car_arrived, name)
        bus.subscribe(f"parking.{lot_id}.car_left", self._on_car_left, name)

    def _log(self, msg):
        print(f"{COLOR}[{self.name}]{RESET} {msg}")

    def available_spaces(self):
        return [s.id for s in self.spaces.values() if s.status == "FREE"]

    def get_status(self):
        return {
            "lot_id": self.id,
            "name": self.name,
            "hourly_rate": self.hourly_rate,
            "free": len(self.available_spaces()),
            "total": len(self.spaces),
        }

    def _on_book(self, msg):
        with self._lock:
            space_id = msg["space_id"]
            user_id = msg["user_id"]
            space = self.spaces.get(space_id)
            if not space:
                bus.publish("booking.failed", {
                    "user_id": user_id, "reason": "vaga_inexistente",
                })
                return
            if space.status != "FREE":
                bus.publish("booking.failed", {
                    "user_id": user_id, "reason": "vaga_indisponivel",
                })
                return
            space.status = "BOOKED"
            space.led = "YELLOW"
            space.user_id = user_id
            self._log(
                f"Vaga {space_id} reservada para {user_id} "
                f"-> SetStatus::Booked, LED amarelo"
            )
            bus.publish("booking.confirmed", {
                "user_id": user_id,
                "lot_id": self.id,
                "space_id": space_id,
                "rate": self.hourly_rate,
            })

    def _on_car_arrived(self, msg):
        with self._lock:
            space_id = msg["space_id"]
            plate = msg["plate"]
            space = self.spaces.get(space_id)
            if not space or space.status != "BOOKED":
                self._log(f"Chegada ignorada (vaga {space_id} nao reservada)")
                return
            space.status = "OCCUPIED"
            space.led = "RED"
            space.plate = plate
            space.entry_time = time.time()
            self._log(
                f"Vaga {space_id} ocupada por '{plate}' "
                f"-> SetStatus::Occupied, LED vermelho"
            )
            bus.publish("parking.occupied", {
                "user_id": space.user_id,
                "lot_id": self.id,
                "space_id": space_id,
                "plate": plate,
                "entry_time": space.entry_time,
            })

    def _on_car_left(self, msg):
        with self._lock:
            space_id = msg["space_id"]
            space = self.spaces.get(space_id)
            if not space or space.status != "OCCUPIED":
                return
            duration_h = (time.time() - space.entry_time) / 3600

            cost = max(self.hourly_rate * duration_h, self.hourly_rate * 0.25)
            user_id = space.user_id
            plate = space.plate
            space.status = "FREE"
            space.led = "GREEN"
            space.user_id = None
            space.plate = None
            space.entry_time = None
            self._log(
                f"Vaga {space_id} liberada -> SetStatus::Free, LED verde"
            )
            bus.publish("parking.released", {
                "user_id": user_id,
                "lot_id": self.id,
                "space_id": space_id,
                "plate": plate,
                "duration_h": round(duration_h, 4),
                "cost": round(cost, 2),
            })
