"""
Cenario simulado (replica o diagrama de sequencia do relatorio):
  1. Inicializa todos os subsistemas autonomos
  2. Usuario abre o app e busca estacionamentos
  3. Usuario reserva uma vaga          -> LED amarelo
  4. Usuario chega ao estacionamento   -> sensor + camera OCR
  5. Sistema marca como ocupada        -> LED vermelho
  6. Defesa Civil dispara alerta       -> notificacao push no app
  7. Usuario sai                       -> sensor detecta saida
  8. Cobranca eh processada            -> gateway externo
  9. Vaga volta a ficar livre          -> LED verde
"""
import time
from middleware import Middleware
from systems.parking_management import ParkingLot
from systems.iot_sensors import IoTSensor, CameraOCR
from systems.street_cameras import StreetCamera
from systems.payment_gateway import PaymentGateway
from systems.civil_defense import CivilDefenseSystem
from systems.mobile_app import MobileApp

def banner(text):
    print(f"\n\033[1m\033[97m{'=' * 72}\033[0m")
    print(f"\033[1m\033[97m  {text}\033[0m")
    print(f"\033[1m\033[97m{'=' * 72}\033[0m\n")


def main():
    banner("INICIANDO O SoS - Sistema de Estacionamento Inteligente")

    middleware = Middleware()

    lot_a = ParkingLot("LOT01", "Estac. Centro", hourly_rate=8.00, total_spaces=4)
    lot_b = ParkingLot("LOT02", "Estac. Shopping", hourly_rate=12.00, total_spaces=6)
    middleware.register_parking_lot(lot_a)
    middleware.register_parking_lot(lot_b)

    rua_halfeld = StreetCamera("Halfeld", total_spots=20)
    middleware.register_street_camera(rua_halfeld)

    payment = PaymentGateway("PixPay")
    middleware.register_payment(payment)

    defesa_civil = CivilDefenseSystem()

    sensor_v01 = IoTSensor("LOT01", "V01")
    camera_lot01 = CameraOCR("LOT01")

    user = MobileApp(user_id="user42", plate="ABC1D23", middleware=middleware)
    time.sleep(0.3)

    banner("ETAPA 1 - Usuario abre o app e busca vagas")
    user.search_parking()
    time.sleep(0.5)

    banner("ETAPA 2 - Usuario reserva a vaga V01 do Estac. Centro")
    user.reserve("LOT01", "V01")
    time.sleep(0.7)

    banner("ETAPA 3 - Usuario chega ao estacionamento")
    print("\033[97m[USUARIO]\033[0m Chegando ao estacionamento...")
    time.sleep(0.3)
    sensor_v01.detect_car(user.plate)        
    plate = camera_lot01.read_plate(user.plate)  
    middleware.notify_car_arrived("LOT01", "V01", plate)
    time.sleep(0.7)

    banner("ETAPA 4 - Defesa Civil emite alerta de enchente")
    defesa_civil.trigger_flood_alert(zone="Centro", severity="alto")
    time.sleep(0.7)

    banner("ETAPA 5 - Usuario decide sair (acionado pelo alerta)")
    print("\033[97m[USUARIO]\033[0m Saindo da vaga...")
    sensor_v01.detect_car_leaving()
    middleware.notify_car_left("LOT01", "V01")
    time.sleep(1.2)

    banner("ETAPA 6 - Estado final do SoS")
    for r in middleware.list_available_parking():
        rate = f"R${r['hourly_rate']:.2f}/h" if r.get("hourly_rate") else "publico"
        print(f"   - {r['name']}: {r['free']}/{r['total']} vagas livres ({rate})")

    print("\n\033[92m[OK] Simulacao concluida.\033[0m\n")

if __name__ == "__main__":
    main()
