
def test_register(client):
    response = client.post("/register",
        json={
            "username": "ujwal",
            "email": "ujwal@test.com",
            "password": "password123"
        }
    )
    assert response.status_code==201
    assert response.json["message"]=="Registered successfully"
def test_login(client):
    client.post("/register",
        json={
            "username": "ujwal",
            "email": "ujwal@test.com",
            "password": "password123"
        })
    response = client.post("/login",
        json={
            "email": "ujwal@test.com",
            "password": "password123"
        })
    assert response.status_code==200
    assert "access_token" in response.json
def test_add_expense(auth_client):
    response = auth_client.post("/expenses",
        json={
            "title": "Lunch",
            "amount": 250,
            "category": "Food",
            "description": "Lunch expense"
        }
    )
    assert response.status_code==201
def test_get_expense(auth_client):
    auth_client.post("/expenses",
        json={
            "title": "Lunch",
            "amount": 250,
            "category": "Food",
            "description": "Lunch expense"
        })
    response = auth_client.get("/expenses")
    assert response.status_code == 200
    assert len(response.json["expenses"]) == 1
    assert response.json["expenses"][0]["title"] == "Lunch"
def test_update_expense(auth_client):
    created = auth_client.post("/expenses",
        json={"title": "Lunch",
            "amount": 250,
            "category": "Food",
            "description": "Lunch expense"
        }
    )
    expense_id=created.json["expense_id"]
    response=auth_client.put(
        f"/expenses/{expense_id}",
        json={"amount": 300}
    )
    assert response.status_code == 200
def test_delete_expense(auth_client):
    created = auth_client.post("/expenses",
        json={
            "title": "Lunch",
            "amount": 250,
            "category": "Food",
            "description": "Lunch expense"
        }
    )
    expense_id = created.json["expense_id"]
    response = auth_client.delete(
        f"/expenses/{expense_id}"
    )
    assert response.status_code == 200
def test_unauthorized(client):
    response = client.get("/expenses")
    assert response.status_code == 401
