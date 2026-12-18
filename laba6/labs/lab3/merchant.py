from .game_errors import InsufficientGoldError
class Merchant:
    prices = {'sword':20,'magic_sword':60,'armor':30,'amulet':15,'dragon_sword':100}
    prices.update({"iron-sword":80,"elven-bow":80,"ember-staff":80,"chainmail":40,"plate-armor":100,"linen-robe":15,"starter-sword":20,"starter-bow":20,"starter-staff":20,"leather-armor":20})
    showcase_codes = ("iron-sword", "elven-bow", "ember-staff", "chainmail", "plate-armor")
    def __init__(self, registry): self.registry=registry
    def code(self,item):
        return next((c for c,p in self.registry.items.items() if p.name==item.name),item.name)
    def price(self,item): return self.prices.get(self.code(item),item.power)
    def sell_price(self,item): return max(1,self.price(item)//2)
    def buy(self,hero,code):
        item=self.registry.create(code)
        price=self.price(item)
        if hero.gold<price: raise InsufficientGoldError(price,hero.gold)
        hero.gold-=price; hero.add_item(item); return item
    def sell(self,hero,index):
        if not 0<=index<len(hero.inventory): raise ValueError('Неверный индекс')
        item=hero.inventory.pop(index); hero.gold+=self.sell_price(item); return item
