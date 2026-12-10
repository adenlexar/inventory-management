"""
Tests for restocking order API endpoints.
"""
import pytest

import main


@pytest.fixture(autouse=True)
def clear_restocking_orders():
    """Orders live in a module-level list; reset it so tests stay independent."""
    main.restocking_orders.clear()
    yield
    main.restocking_orders.clear()


class TestRestockingEndpoints:
    """Test suite for restocking-order endpoints."""

    def test_demand_forecasts_include_cost_and_lead_time(self, client):
        """Test that forecasts expose the fields restocking needs."""
        data = client.get("/api/demand").json()
        for forecast in data:
            assert isinstance(forecast["unit_cost"], (int, float))
            assert forecast["unit_cost"] > 0
            assert isinstance(forecast["lead_time_days"], int)
            assert forecast["lead_time_days"] > 0

    def test_get_restocking_orders_empty(self, client):
        """Test that no orders exist before any are submitted."""
        response = client.get("/api/restocking-orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_restocking_order_total_calculation(self, client):
        """Test that line and order totals use server-side prices."""
        forecasts = {f["item_sku"]: f for f in client.get("/api/demand").json()}

        response = client.post("/api/restocking-orders", json={"items": [
            {"sku": "WDG-001", "quantity": 10, "unit_cost": 0.01},  # client price must be ignored
            {"sku": "GSK-203", "quantity": 4},
        ]})
        assert response.status_code == 201

        order = response.json()
        assert order["order_number"] == "RST-0001"
        assert order["status"] == "Submitted"
        assert len(order["items"]) == 2

        expected = 10 * forecasts["WDG-001"]["unit_cost"] + 4 * forecasts["GSK-203"]["unit_cost"]
        assert abs(order["total_cost"] - expected) < 0.01
        for line in order["items"]:
            assert line["unit_cost"] == forecasts[line["sku"]]["unit_cost"]
            assert line["name"] == forecasts[line["sku"]]["item_name"]

    def test_create_restocking_order_lead_time_is_slowest_item(self, client):
        """Test that order lead time is the max of its items' lead times."""
        forecasts = {f["item_sku"]: f for f in client.get("/api/demand").json()}
        skus = ["WDG-001", "MTR-304", "FLT-405"]

        order = client.post("/api/restocking-orders", json={
            "items": [{"sku": s, "quantity": 1} for s in skus]
        }).json()

        assert order["lead_time_days"] == max(forecasts[s]["lead_time_days"] for s in skus)
        assert "T" in order["order_date"]
        assert order["expected_delivery"] > order["order_date"]

    def test_get_restocking_orders_newest_first(self, client):
        """Test that submitted orders are listed newest first."""
        client.post("/api/restocking-orders", json={"items": [{"sku": "WDG-001", "quantity": 1}]})
        client.post("/api/restocking-orders", json={"items": [{"sku": "BRG-102", "quantity": 1}]})

        data = client.get("/api/restocking-orders").json()
        assert [o["order_number"] for o in data] == ["RST-0002", "RST-0001"]

    @pytest.mark.parametrize("items", [
        [],
        [{"sku": "NOPE-999", "quantity": 5}],
        [{"sku": "WDG-001", "quantity": 0}],
        [{"sku": "WDG-001", "quantity": -3}],
    ])
    def test_create_restocking_order_invalid_input(self, client, items):
        """Test that empty, unknown-SKU and non-positive orders are rejected."""
        response = client.post("/api/restocking-orders", json={"items": items})
        assert response.status_code == 400
        assert "detail" in response.json()
        assert client.get("/api/restocking-orders").json() == []
