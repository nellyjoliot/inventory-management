"""Tests for restocking order endpoints."""


def test_demand_has_restock_fields(client):
    data = client.get("/api/demand").json()
    assert data
    for item in data:
        assert item["unit_cost"] > 0
        assert item["lead_time_days"] > 0
        assert item["current_stock"] >= 0


def test_create_and_list_restock_order(client):
    payload = {"budget": 5000, "items": [
        {"item_sku": "WDG-001", "quantity": 100},
        {"item_sku": "MTR-304", "quantity": 5},
    ]}
    res = client.post("/api/restock-orders", json=payload)
    assert res.status_code == 201
    order = res.json()
    assert order["total_cost"] == round(100 * 18.50 + 5 * 215.00, 2)
    assert order["lead_time_days"] == 21  # longest item lead time
    assert order["estimated_delivery"]
    listed = client.get("/api/restock-orders").json()
    assert listed[0]["id"] == order["id"]


def test_restock_order_rejects_over_budget(client):
    res = client.post("/api/restock-orders", json={"budget": 10, "items": [{"item_sku": "WDG-001", "quantity": 100}]})
    assert res.status_code == 400


def test_restock_order_rejects_unknown_sku_and_empty(client):
    assert client.post("/api/restock-orders", json={"budget": 100, "items": [{"item_sku": "NOPE", "quantity": 1}]}).status_code == 400
    assert client.post("/api/restock-orders", json={"budget": 100, "items": []}).status_code == 400
