from message_bus import bus

COLOR = "\033[95m" 
RESET = "\033[0m"


class Middleware:
    def __init__(self):
        self.parking_lots = {}    
        self.street_cams = {}      
        self.payment = None

        bus.subscribe(
            "parking.released", self._on_parking_released, "Middleware"
        )

    def _log(self, msg):
        print(f"{COLOR}[MIDDLEWARE]{RESET} {msg}")

    def register_parking_lot(self, lot):
        self.parking_lots[lot.id] = lot
        self._log(f"Estacionamento '{lot.name}' integrado ao SoS")

    def register_street_camera(self, cam):
        self.street_cams[cam.street_name] = cam
        self._log(f"Camera de rua '{cam.street_name}' integrada ao SoS")

    def register_payment(self, payment):
        self.payment = payment
        self._log(f"Gateway de pagamento '{payment.name}' integrado ao SoS")

    def list_available_parking(self):
        self._log("GET /parking/available")
        results = []
        for lot in self.parking_lots.values():
            results.append(lot.get_status())
        for cam in self.street_cams.values():
            s = cam.get_status()
            results.append({
                "name": f"Rua {s['street']} (publico)",
                "free": s["free"],
                "total": s["total"],
                "hourly_rate": 0.0,
            })
        return results

    def reserve_space(self, user_id, lot_id, space_id):
        self._log(
            f"POST /reservations user={user_id} lot={lot_id} space={space_id}"
        )
        bus.publish(f"parking.{lot_id}.book", {
            "user_id": user_id, "space_id": space_id,
        })

    def notify_car_arrived(self, lot_id, space_id, plate):
        self._log(
            f"Encaminhando chegada de '{plate}' para {lot_id}/{space_id}"
        )
        bus.publish(f"parking.{lot_id}.car_arrived", {
            "space_id": space_id, "plate": plate,
        })

    def notify_car_left(self, lot_id, space_id):
        self._log(f"Encaminhando saida de {lot_id}/{space_id}")
        bus.publish(f"parking.{lot_id}.car_left", {
            "space_id": space_id,
        })

    def _on_parking_released(self, msg):
        self._log(
            f"Vaga {msg['lot_id']}/{msg['space_id']} liberada - "
            f"acionando cobranca de R${msg['cost']:.2f}"
        )
        bus.publish("payment.charge", {
            "user_id": msg["user_id"], "amount": msg["cost"],
        })
