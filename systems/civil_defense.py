from message_bus import bus

COLOR = "\033[31m"
RESET = "\033[0m"


class CivilDefenseSystem:
    def __init__(self):
        bus.subscribe("defense.alert", self._on_alert, "DefesaCivil")

    def _on_alert(self, msg):
        zone = msg["zone"]
        kind = msg["kind"]
        severity = msg["severity"]
        print(
            f"{COLOR}[DEFESA CIVIL]{RESET} ALERTA {severity.upper()}: "
            f"{kind} em {zone}"
        )

        bus.publish("user.alert", {
            "zone": zone,
            "kind": kind,
            "severity": severity,
            "message": (
                f"ALERTA! Risco de {kind} na regiao {zone}. "
                f"Retorne ao seu veiculo o quanto antes."
            ),
        })

    def trigger_flood_alert(self, zone, severity="alto"):

        bus.publish("defense.alert", {
            "zone": zone, "kind": "enchente", "severity": severity,
        })
