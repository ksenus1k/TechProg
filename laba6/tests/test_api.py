from fastapi.testclient import TestClient
from labs.lab6.app import create_app

def test_game(tmp_path):
    c=TestClient(create_app(tmp_path/'heroes.json')); p='/api/v1'
    for path in ('hero-classes','locations','tactics','shop/items','heroes'):
        assert c.get(p+'/'+path).status_code==200
    data={'name':'Arthur','heroClassCode':'warrior'}
    assert c.post(p+'/heroes',json=data).status_code==201
    assert c.post(p+'/heroes',json=data).status_code==409
    h=p+'/heroes/Arthur'
    assert c.get(h).status_code==200
    assert c.get(p+'/heroes/missing').status_code==404
    assert c.post(h+'/purchases',json={'itemCode':'magic_sword'}).status_code==409
    assert c.post(h+'/purchases',json={'itemCode':'sword'}).json()['hero']['gold']==30
    assert c.post(h+'/equipment-changes',json={'inventoryIndex':0}).status_code==200
    assert c.post(h+'/sales',json={'inventoryIndex':0}).status_code==200
    assert c.post(h+'/sales',json={'inventoryIndex':99}).status_code==400
    assert c.get(h+'/expeditions').json()==[]
    assert c.post(h+'/expeditions',json={'locationCode':'forest','tacticCode':'balanced'}).status_code==200
    assert len(c.get(h+'/expeditions').json())==1
    assert c.get('/docs').status_code==200

def test_contract_errors(tmp_path):
    c=TestClient(create_app(tmp_path/'heroes.json')); p='/api/v1/heroes'
    r=c.post(p,json={'name':' ','heroClassCode':'warrior'})
    assert r.status_code==400 and r.json()['fields']
    data={'name':'Маг Артур','heroClassCode':'mage','gold':999}
    r=c.post(p,json=data)
    assert r.status_code==201 and r.json()['gold']==50
    assert c.get(r.headers['Location']).json()['name']==data['name']
    assert c.post(p,json=data).json()['code']=='HERO_NAME_TAKEN'
    assert c.get(p+'/missing/expeditions').json()['code']=='HERO_NOT_FOUND'
    assert c.post(p,json={'name':'Other','heroClassCode':'bad'}).json()['code']=='UNKNOWN_CODE'

def test_persistence(tmp_path):
    path=tmp_path/'heroes.json'; c=TestClient(create_app(path)); p='/api/v1/heroes'
    c.post(p,json={'name':'Arthur','heroClassCode':'warrior'})
    h=p+'/Arthur'; c.post(h+'/purchases',json={'itemCode':'sword'})
    c=TestClient(create_app(path))
    assert c.get(h).json()['gold']==30
    assert len(c.get(h).json()['inventory'])==1
    assert c.get(h+'/expeditions').json()==[]
    assert len(c.get('/openapi').json()['paths'])==10
