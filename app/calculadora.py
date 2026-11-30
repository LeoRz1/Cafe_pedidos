from dataclasses import dataclass
from datetime import date, datetime
from typing import Callable
from zoneinfo import ZoneInfo

from app import menu

UMBRAL_DESCUENTO = 50_000
MAX_UNIDADES = 10
CUPONES = {"CAFE10": 10_000}
CAFE_DE_LA_CASA = "CAFE_CASA"
MARTES = 1  # date.weekday(): lunes = 0, martes = 1


class PedidoInvalido(Exception):
    pass


@dataclass(frozen=True)
class Item:
    codigo: str
    cantidad: int


@dataclass(frozen=True)
class Resumen:
    subtotal: int
    descuento: int
    total: int


def hoy_en_bogota() -> date:
    return datetime.now(ZoneInfo("America/Bogota")).date()


class CalculadoraPedido:
    def __init__(self, hoy: Callable[[], date] = hoy_en_bogota):
        self.hoy = hoy  # lo usaremos en la Parte 5

    def calcular(self, items: list[Item], cupon: str | None = None) -> Resumen:
        if not items:
            raise PedidoInvalido("El pedido no tiene productos")
        subtotal = 0
        unidades: dict[str, int] = {}
        for item in items:
            if item.cantidad < 1:
                raise PedidoInvalido(f"Cantidad inválida para {item.codigo}")
            producto = menu.buscar(item.codigo)
            if producto is None:
                raise PedidoInvalido(f"No existe el producto {item.codigo}")
            unidades[item.codigo] = unidades.get(item.codigo, 0) + item.cantidad
            if unidades[item.codigo] > MAX_UNIDADES:
                raise PedidoInvalido(f"Máximo {MAX_UNIDADES} unidades de {item.codigo}")
            subtotal += self._precio_del_dia(producto) * item.cantidad
        descuento = subtotal // 10 if subtotal >= UMBRAL_DESCUENTO else 0
        if cupon is not None:
            valor_cupon = CUPONES.get(cupon)
            if valor_cupon is None:
                raise PedidoInvalido("Cupón inválido")
            descuento += min(valor_cupon, subtotal - descuento)
        return Resumen(subtotal, descuento, subtotal - descuento)

    def _precio_del_dia(self, producto: menu.Producto) -> int:
        if self.hoy().weekday() == MARTES and producto.codigo == CAFE_DE_LA_CASA:
            return producto.precio // 2
        return producto.precio
