import time
from message_bus import bus

COLOR = "\033[32m"
RESET = "\033[0m"


class IoTSensor:
    def __init__(self, lot_id, space_id):
        self.lot_id = lot_id
        self.space_id = space_id

    def detect_car(self, plate):
        print(
            f"{COLOR}[SENSOR {self.lot_id}/{self.space_id}]{RESET} "
            f"Presenca detectada"
        )
        bus.publish("iot.car_detected", {
            "lot_id": self.lot_id,
            "space_id": self.space_id,
            "plate": plate,
            "timestamp": time.time(),
        })

    def detect_car_leaving(self):
        print(
            f"{COLOR}[SENSOR {self.lot_id}/{self.space_id}]{RESET} "
            f"Vaga vazia detectada"
        )
        bus.publish("iot.car_left", {
            "lot_id": self.lot_id,
            "space_id": self.space_id,
            "timestamp": time.time(),
        })


class CameraOCR:
    def __init__(self, lot_id):
        self.lot_id = lot_id

    def read_plate(self, plate):
        print(f"{COLOR}[CAMERA {self.lot_id}]{RESET} Capturando imagem...")
        time.sleep(0.2)
        print(f"{COLOR}[CAMERA {self.lot_id}]{RESET} OCR concluido: '{plate}'")
        bus.publish("iot.plate_read", {
            "lot_id": self.lot_id,
            "plate": plate,
            "timestamp": time.time(),
        })
        return plate
