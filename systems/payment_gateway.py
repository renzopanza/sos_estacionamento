import random
import time
from message_bus import bus

COLOR = "\033[35m"
RESET = "\033[0m"


class PaymentGateway:
    def __init__(self, name="PixPay"):
        self.name = name
        bus.subscribe("payment.charge", self._on_charge, name)

    def _on_charge(self, msg):
        user_id = msg["user_id"]
        amount = msg["amount"]
        print(
            f"{COLOR}[{self.name}]{RESET} Processando cobranca de "
            f"R${amount:.2f} para {user_id}..."
        )
        time.sleep(0.3)

        approved = random.random() > 0.05
        if approved:
            tx_id = f"TX{random.randint(100000, 999999)}"
            print(
                f"{COLOR}[{self.name}]{RESET} "
                f"Pagamento APROVADO. Transacao: {tx_id}"
            )
            bus.publish("payment.approved", {
                "user_id": user_id, "amount": amount, "tx_id": tx_id,
            })
        else:
            print(f"{COLOR}[{self.name}]{RESET} Pagamento RECUSADO")
            bus.publish("payment.failed", {
                "user_id": user_id, "amount": amount,
            })
