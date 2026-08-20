from app.components.arduino import ArduinoUnoComponent, ArduinoNanoComponent, ArduinoMegaComponent, ESP32Component
from app.components.breadboard import BreadboardComponent
from app.components.display import LCD1602Component
from app.components.actuators import ServoComponent
from app.components.passive import LEDComponent, ResistorComponent, PotentiometerComponent
from app.components.sensors import HCSR04Component, DHT11Component
from app.components.peripherals import PushButtonComponent, BuzzerComponent, LDRComponent, PIRSensorComponent

COMPONENT_REGISTRY: list[tuple[str, str, str]] = []
COMPONENT_TYPES: dict[str, type] = {
    "arduino_uno": ArduinoUnoComponent,
    "arduino_nano": ArduinoNanoComponent,
    "arduino_mega": ArduinoMegaComponent,
    "esp32": ESP32Component,
    "breadboard": BreadboardComponent,
    "lcd1602": LCD1602Component,
    "servo": ServoComponent,
    "led": LEDComponent,
    "resistor": ResistorComponent,
    "potentiometer": PotentiometerComponent,
    "hc_sr04": HCSR04Component,
    "dht11": DHT11Component,
    "push_button": PushButtonComponent,
    "buzzer": BuzzerComponent,
    "ldr": LDRComponent,
    "pir": PIRSensorComponent,
}


def _reload_registry() -> None:
    global COMPONENT_REGISTRY
    COMPONENT_REGISTRY = []
    for comp_type, cls in COMPONENT_TYPES.items():
        display_name = cls().name
        COMPONENT_REGISTRY.append(("Built-in", display_name, comp_type))


def create_component(comp_type: str):
    component_cls = COMPONENT_TYPES.get(comp_type)
    if component_cls is None:
        return None
    return component_cls()


_reload_registry()
