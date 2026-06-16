# SoS - Sistema de Estacionamento Inteligente

Simulação em Python do System of Systems (SoS) colaborativo descrito no
relatório técnico. O foco está em **representar a autonomia dos
subsistemas** e a **orquestração via middleware**, características
centrais de um SoS.

## Como rodar

```bash
cd sos_estacionamento
python3 main.py
```

Sem dependências externas (apenas biblioteca padrão).

## Arquitetura

```
                       +-----------------+
                       |   Mobile App    |  (subscriber + chamadas REST)
                       +--------+--------+
                                |
            REST                |              user.alert
            (sincrono)          v
                       +-----------------+
   +-------------------|   Middleware    |--------------------+
   |                   | (orquestrador)  |                    |
   |                   +--------+--------+                    |
   |                            |                             |
   |              publish/subscribe via bus                   |
   |   (assincrono - simula RabbitMQ/Kafka, MQTT)             |
   |                            |                             |
   v                            v                             v
+-----------+         +-------------------+         +-------------------+
| Sensores  |         |   ParkingLot(s)   |         | Payment Gateway   |
|   IoT     |-------->| (autonomos, cada  |<--------|  (gov. externa)   |
| + Camera  |  bus    |  um por empresa)  |  bus    +-------------------+
+-----------+         +-------------------+
                              |
                              | bus
                              v
                      +----------------+         +------------------+
                      | Cameras de rua |         | Defesa Civil     |
                      | (Prefeitura)   |         | (alerta enchente)|
                      +----------------+         +------------------+
```

## Mapeamento documento -> codigo

| Subsistema do relatório                        | Arquivo                                |
|------------------------------------------------|----------------------------------------|
| Sistema de gestão dos estacionamentos          | `systems/parking_management.py`        |
| Dispositivos e sensores IoT (privados)         | `systems/iot_sensors.py`               |
| Câmeras com sensores nas ruas (público)        | `systems/street_cameras.py`            |
| Middleware (orquestrador)                      | `middleware.py`                        |
| Aplicativo móvel                               | `systems/mobile_app.py`                |
| Integração com Defesa Civil                    | `systems/civil_defense.py`             |
| Sistema de pagamento facilitado                | `systems/payment_gateway.py`           |
| Mensageria (RabbitMQ/Kafka) + tradução HTTP↔MQTT | `message_bus.py` + `middleware.py`    |

## Cenário simulado por `main.py`

Replica o **Diagrama de Sequência** do relatório:

1. Usuário abre o app -> consulta vagas (REST)
2. Usuário reserva V01 -> LED **amarelo**, `SetStatus::Booked`
3. Usuário chega -> sensor detecta + câmera roda OCR (`ImageToText`)
4. Middleware encaminha placa -> LED **vermelho**, `SetStatus::Occupied`
5. Defesa Civil emite alerta de enchente -> push notification no app
6. Usuário sai -> sensor detecta -> middleware aciona cobrança
7. Gateway processa pagamento -> comprovante para o usuário
8. LED **verde**, `SetStatus::Free`

## Características do SoS demonstradas

- **Autonomia operacional**: cada estacionamento é uma instância
  independente com sua própria taxa horária e governança.
- **Autonomia gerencial**: payment gateway e Defesa Civil têm
  governança externa (empresas e órgão público).
- **Heterogeneidade**: comunicação síncrona (REST) e assíncrona
  (publish/subscribe simulando MQTT/Kafka) coexistem.
- **Distribuição geográfica**: múltiplos estacionamentos + câmeras
  de rua em locais distintos.
- **Evolução independente**: cada arquivo pode ser substituído sem
  afetar os demais — basta manter os contratos de tópicos no bus.
- **Tolerância a falhas**: se o payment falha (5% de chance simulada),
  os demais sistemas continuam operando normalmente.

## Estrutura de arquivos

```
sos_estacionamento/
├── main.py                       # Cenário de demonstração
├── message_bus.py                # Bus pub/sub (simula RabbitMQ/Kafka)
├── middleware.py                 # Orquestrador do SoS
├── README.md                     # Este arquivo
└── systems/
    ├── __init__.py
    ├── parking_management.py     # Estacionamentos privados
    ├── iot_sensors.py            # Sensores + câmera OCR
    ├── street_cameras.py         # Câmeras públicas (Prefeitura)
    ├── payment_gateway.py        # Gateway de pagamento
    ├── civil_defense.py          # Alertas da Defesa Civil
    └── mobile_app.py             # App do usuário final
```

## Tópicos do bus (contratos de integração)

| Tópico                            | Publisher           | Subscriber          |
|-----------------------------------|---------------------|---------------------|
| `parking.{lot}.book`              | Middleware          | ParkingLot          |
| `parking.{lot}.car_arrived`       | Middleware          | ParkingLot          |
| `parking.{lot}.car_left`          | Middleware          | ParkingLot          |
| `booking.confirmed` / `.failed`   | ParkingLot          | MobileApp           |
| `parking.occupied` / `.released`  | ParkingLot          | MobileApp, Middleware |
| `iot.car_detected` / `.car_left`  | IoTSensor           | (observable)        |
| `iot.plate_read`                  | CameraOCR           | (observable)        |
| `payment.charge`                  | Middleware          | PaymentGateway      |
| `payment.approved` / `.failed`    | PaymentGateway      | MobileApp           |
| `defense.alert`                   | CivilDefenseSystem  | CivilDefenseSystem  |
| `user.alert`                      | CivilDefenseSystem  | MobileApp           |
| `user.ack`                        | MobileApp           | (observable)        |
