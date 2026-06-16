from message_bus import bus

COLOR = "\033[93m"
RESET = "\033[0m"


class MobileApp:
    def __init__(self, user_id, plate, middleware):
        self.user_id = user_id
        self.plate = plate
        self.middleware = middleware
        self.current_lot = None
        self.current_space = None

        bus.subscribe("booking.confirmed", self._on_booking_confirmed, f"App-{user_id}")
        bus.subscribe("booking.failed", self._on_booking_failed, f"App-{user_id}")
        bus.subscribe("parking.occupied", self._on_parking_occupied, f"App-{user_id}")
        bus.subscribe("parking.released", self._on_parking_released, f"App-{user_id}")
        bus.subscribe("payment.approved", self._on_payment_approved, f"App-{user_id}")
        bus.subscribe("payment.failed", self._on_payment_failed, f"App-{user_id}")
        bus.subscribe("user.alert", self._on_user_alert, f"App-{user_id}")

    def _log(self, msg):
        print(f"{COLOR}[APP {self.user_id}]{RESET} {msg}")

    def search_parking(self):
        self._log("Buscando estacionamentos proximos...")
        results = self.middleware.list_available_parking()
        for r in results:
            rate = f"R${r['hourly_rate']:.2f}/h" if r.get("hourly_rate") else "publico"
            self._log(f"   - {r['name']} | {r['free']}/{r['total']} vagas | {rate}")
        return results

    def reserve(self, lot_id, space_id):
        self._log(f"Solicitando reserva de {space_id} em {lot_id}...")
        self.current_lot = lot_id
        self.current_space = space_id
        self.middleware.reserve_space(self.user_id, lot_id, space_id)

    def _on_booking_confirmed(self, msg):
        if msg["user_id"] != self.user_id:
            return
        self._log(
            f"[OK] Reserva confirmada em {msg['lot_id']}/{msg['space_id']} "
            f"(R${msg['rate']:.2f}/h)"
        )

    def _on_booking_failed(self, msg):
        if msg["user_id"] != self.user_id:
            return
        self._log(f"[X] Reserva recusada: {msg['reason']}")

    def _on_parking_occupied(self, msg):
        if msg.get("user_id") != self.user_id:
            return
        self._log(
            f"[OK] Carro reconhecido em {msg['lot_id']}/{msg['space_id']}. "
            f"Boa estadia!"
        )
        bus.publish("user.ack", {"user_id": self.user_id})

    def _on_parking_released(self, msg):
        if msg.get("user_id") != self.user_id:
            return
        self._log(
            f"Saida registrada. Tempo: {msg['duration_h']:.4f}h | "
            f"Valor: R${msg['cost']:.2f}"
        )

    def _on_payment_approved(self, msg):
        if msg["user_id"] != self.user_id:
            return
        self._log(
            f"[OK] Pagamento de R${msg['amount']:.2f} aprovado. "
            f"Comprovante: {msg['tx_id']}"
        )

    def _on_payment_failed(self, msg):
        if msg["user_id"] != self.user_id:
            return
        self._log(f"[X] Pagamento de R${msg['amount']:.2f} recusado")

    def _on_user_alert(self, msg):
        self._log(f"[!] {msg['message']}")
