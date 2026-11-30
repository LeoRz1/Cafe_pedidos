from datetime import date

from fastapi.testclient import TestClient

from app import main
from app.calculadora import CalculadoraPedido
from app.main import app

cliente = TestClient(app)


def test_calcula_el_total_de_un_pedido():
    respuesta = cliente.post("/api/pedidos/total", json=[
        {"codigo": "TINTO", "cantidad": 2},
        {"codigo": "PANDEBONO", "cantidad": 1},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json()["total"] == 9500


def test_pedido_vacio_responde_400():
    respuesta = cliente.post("/api/pedidos/total", json=[])

    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "El pedido no tiene productos"}


URL = "/api/pedidos/total"
MARTES = date(2026, 11, 3)


def test_el_martes_el_cafe_de_la_casa_cuesta_la_mitad(monkeypatch):  # R4
    monkeypatch.setattr(main, "calculadora", CalculadoraPedido(hoy=lambda: MARTES))

    respuesta = cliente.post(URL, json=[{"codigo": "CAFE_CASA", "cantidad": 1}])

    assert respuesta.status_code == 200
    assert respuesta.json() == {"subtotal": 16_000, "descuento": 0, "total": 16_000}


def test_cupon_cafe10_descuenta_10000_adicionales():  # R5
    respuesta = cliente.post(f"{URL}?cupon=CAFE10", json=[
        {"codigo": "CAPUCHINO", "cantidad": 2},
        {"codigo": "CAFE_CASA", "cantidad": 1},
        {"codigo": "TINTO", "cantidad": 1},
    ])

    assert respuesta.status_code == 200
    assert respuesta.json() == {"subtotal": 50_000, "descuento": 15_000, "total": 35_000}


def test_cupon_desconocido_responde_400():  # R5
    respuesta = cliente.post(f"{URL}?cupon=ABC", json=[{"codigo": "TINTO", "cantidad": 2}])

    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Cupón inválido"}


def test_mas_de_10_unidades_de_un_producto_responde_400():  # R6
    respuesta = cliente.post(URL, json=[
        {"codigo": "TINTO", "cantidad": 6},
        {"codigo": "TINTO", "cantidad": 5},
    ])

    assert respuesta.status_code == 400
    assert respuesta.json() == {"detail": "Máximo 10 unidades de TINTO"}