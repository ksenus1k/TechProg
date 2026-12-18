import pytest
from fastapi.testclient import TestClient

from labs.lab6.app import create_app


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "heroes.json")) as client:
        yield client


def test_read_created_hero(client):
    # Arrange
    request = {"name": "Маг Артур", "heroClassCode": "mage"}

    # Act
    created = client.post("/api/v1/heroes", json=request)
    location = created.headers["Location"]
    loaded = client.get(location)

    # Assert
    assert created.status_code == 201
    assert location.startswith("/api/v1/heroes/%D0%9C")
    assert "%20" in location
    assert loaded.status_code == 200
    assert loaded.json() == created.json()
    assert loaded.json()["name"] == "Маг Артур"


def test_blank_name(client):
    # Arrange
    request = {"name": " ", "heroClassCode": "mage"}

    # Act
    response = client.post("/api/v1/heroes", json=request)

    # Assert
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert response.json()["fields"][0]["field"] == "name"


def test_invalid_index_keeps_item(client):
    # Arrange
    created = client.post("/api/v1/heroes", json={"name": "Merlin", "heroClassCode": "mage"})
    location = created.headers["Location"]
    bought = client.post(f"{location}/purchases", json={"itemCode": "chainmail"})
    assert bought.status_code == 200

    # Act
    sale = client.post(f"{location}/sales", json={"inventoryIndex": 1})
    hero = client.get(location)

    # Assert
    assert sale.status_code == 400
    assert sale.json()["code"] == "INVALID_INVENTORY_INDEX"
    assert hero.status_code == 200
    assert hero.json() == bought.json()["hero"]
    assert hero.json()["inventory"][0]["item"]["code"] == "chainmail"


def test_manual_scenario(client):
    created = client.post('/api/v1/heroes', json={'name':'Merlin','heroClassCode':'mage'})
    h = created.headers['Location']
    assert created.json()['maxHealth'] == 85
    assert created.json()['barrier'] == 30
    assert created.json()['inventory'] == []
    assert client.post(h+'/purchases',json={'itemCode':'iron-sword'}).json()['code']=='INSUFFICIENT_GOLD'
    bought=client.post(h+'/purchases',json={'itemCode':'chainmail'}).json()
    assert bought['goldChange']==-40 and bought['hero']['gold']==10
    equipped=client.post(h+'/equipment-changes',json={'inventoryIndex':0}).json()
    assert equipped['hero']['armor']['code']=='chainmail'
    assert equipped['hero']['inventory'][0]['item']['code']=='linen-robe'
    sold=client.post(h+'/sales',json={'inventoryIndex':0}).json()
    assert sold['hero']['gold']==17 and sold['hero']['inventory']==[]
    result=client.post(h+'/expeditions',json={'locationCode':'forest','tacticCode':'cautious'})
    assert result.status_code==200
    assert client.get(h+'/expeditions').json()==[result.json()['expedition']]
