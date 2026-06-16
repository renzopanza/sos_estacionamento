import threading
from collections import defaultdict
from datetime import datetime

class MessageBus:
    def __init__(self):
        self._subscribers = defaultdict(list)
        self._lock = threading.Lock()

    def subscribe(self, topic, callback, subscriber_name=""):
        with self._lock:
            self._subscribers[topic].append((callback, subscriber_name))

    def publish(self, topic, message):
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"\033[36m[BUS {ts}]\033[0m {topic}  ->  {self._compact(message)}")
        with self._lock:
            subs = list(self._subscribers[topic])
        for callback, name in subs:
            threading.Thread(
                target=self._dispatch,
                args=(callback, message, name),
                daemon=True,
            ).start()

    def _dispatch(self, callback, message, name):
        try:
            callback(message)
        except Exception as e:
            print(f"\033[31m[BUS ERRO]\033[0m entrega para '{name}': {e}")

    @staticmethod
    def _compact(message):
        if isinstance(message, dict):
            return "{" + ", ".join(f"{k}={v}" for k, v in message.items()) + "}"
        return str(message)

bus = MessageBus()