import random
from message_bus import bus

COLOR = "\033[33m" 
RESET = "\033[0m"


class StreetCamera:
    def __init__(self, street_name, total_spots):
        self.street_name = street_name
        self.total_spots = total_spots
        self.occupied_spots = random.randint(0, total_spots // 2)

    def get_status(self):
        return {
            "street": self.street_name,
            "free": self.total_spots - self.occupied_spots,
            "total": self.total_spots,
        }

    def report_flow(self):
        free = self.total_spots - self.occupied_spots
        print(
            f"{COLOR}[CAM RUA {self.street_name}]{RESET} "
            f"{free}/{self.total_spots} vagas livres"
        )
        bus.publish("street.status", self.get_status())

    def car_parked(self, plate):
        if self.occupied_spots < self.total_spots:
            self.occupied_spots += 1
            print(
                f"{COLOR}[CAM RUA {self.street_name}]{RESET} "
                f"Carro '{plate}' estacionou"
            )
            bus.publish("street.car_parked", {
                "street": self.street_name, "plate": plate,
            })

    def car_left(self, plate):
        if self.occupied_spots > 0:
            self.occupied_spots -= 1
            print(
                f"{COLOR}[CAM RUA {self.street_name}]{RESET} "
                f"Carro '{plate}' saiu"
            )
            bus.publish("street.car_left", {
                "street": self.street_name, "plate": plate,
            })
