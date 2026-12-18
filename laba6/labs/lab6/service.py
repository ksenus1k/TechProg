from .requests import *
from .responses import HeroResponse
from .mapper import ApiMapper
from .inventory_errors import InventoryIndexError

class GameApiService:
    def __init__(self, game):
        self.game=game
        self.mapper=ApiMapper(game._merchant, game.hero_classes)
    def hero_classes(self):
        game=self.game
        classes=game.hero_classes
        item=self.mapper.item
        return [dict(code=c,name=n,baseHealth=h,evasion=0.15 if c=="ranger" else 0.0,barrier=30 if c=="mage" else 0,starterKit=[item(i) for i in game.starter_kit(c)]) for c,(n,h) in classes.items()]

    def locations(self):
        game=self.game
        locations=game.location_catalog
        return [dict(code=c,name=n,recommendedLevel=l) for c,n,l in locations]

    def tactics(self):
        return [dict(code=c,name=n,description=d) for c,n,d in [('balanced','Обычная','Баланс'),('aggressive','Агрессивная','Больше атаки'),('cautious','Защитная','Больше защиты')]]

    def shop(self):
        game=self.game
        m=game._merchant
        item=self.mapper.item
        return [item(game.registry.create(c)) for c in m.showcase_codes]

    def heroes(self):
        game=self.game
        hero=self.mapper.hero
        return [hero(h) for h in game.heroes]

    def create_hero(self, body:CreateHeroRequest):
        game=self.game
        hero=self.mapper.hero
        return HeroResponse.model_validate(hero(game.create_hero(body.name,body.hero_class_code)))

    def hero(self, heroName:str):
        game=self.game
        hero=self.mapper.hero
        return hero(game.get_hero(heroName))

    def buy(self, heroName:str,body:PurchaseRequest):
        game=self.game
        item=self.mapper.item
        hero=self.mapper.hero
        h=game.get_hero(heroName);old=h.gold;i=game.buy(heroName,body.item_code);return dict(item=item(i),goldChange=h.gold-old,hero=hero(h))

    def sell(self, heroName:str,body:InventoryRequest):
        game=self.game
        item=self.mapper.item
        hero=self.mapper.hero
        h=game.get_hero(heroName);self.check_inventory(h,body.inventory_index);old=h.gold;i=game.sell(heroName,body.inventory_index);return dict(item=item(i),goldChange=h.gold-old,hero=hero(h))

    def equip(self, heroName:str,body:InventoryRequest):
        game=self.game
        item=self.mapper.item
        hero=self.mapper.hero
        self.check_inventory(game.get_hero(heroName),body.inventory_index)
        return dict(item=item(game.equip_for(heroName,body.inventory_index)),hero=hero(game.get_hero(heroName)))

    def explore(self, heroName:str,body:ExpeditionRequest):
        game=self.game
        hero=self.mapper.hero
        report=self.mapper.report
        r=game.expedition_for(heroName,body.location_code,body.tactic_code);h=game.get_hero(heroName);return dict(expedition=report(r,h),hero=hero(h))

    def journal(self, heroName:str):
        game=self.game
        report=self.mapper.report
        h=game.get_hero(heroName);return [report(r,h) for r in game.reports.get(heroName,[])]


    def check_inventory(self, hero, index):
        if not 0 <= index < len(hero.inventory):
            raise InventoryIndexError()
