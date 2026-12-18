class ApiMapper:
    def __init__(self, merchant, classes):
        self.m = merchant
        self.classes = classes
    def item(self,i):
        if i is None:return None
        armor=i.item_type=='Броня'
        return dict(code=self.m.code(i),name=i.name,type='armor' if armor else 'weapon',description=f'{i.item_type}: {i.power}',price=self.m.price(i),sellPrice=self.m.sell_price(i),damage=None if armor else i.power,minDamage=None if armor else i.power,maxDamage=None if armor else i.power,criticalChance=0.4 if self.m.code(i)=='elven-bow' else None,defense=None if not armor else min(1,i.power/100),enchantments=[dict(code=n,name=n,bonusDamage=b if not armor else 0,bonusDefense=b/100 if armor else 0,bonusPrice=0) for n,b in i.enchantments])
    def hero(self,h):
        code=next(c for c,(n,_) in self.classes.items() if n==h.hero_class)
        return dict(name=h.name,heroClassCode=code,heroClassName=h.hero_class,level=h.level,levelDamageBonus=(h.level-1)*3,evasion=h.evasion,barrier=h.barrier,health=h.health,maxHealth=h.max_health,experience=h.experience,experienceToNextLevel=h.level*100,gold=h.gold,weapon=self.item(h.equipment.get('Оружие')),armor=self.item(h.equipment.get('Броня')),inventory=[dict(inventoryIndex=j,item=self.item(i)) for j,i in enumerate(h.inventory)],achievements=[dict(code=n,name=n,description=n) for n in getattr(h,"achievements",[])])
    def report(self,r,h):
        seed,loc,tac,b,g,x,l,loot=r
        return dict(seed=str(seed),locationCode=loc,tacticCode=tac,battle=dict(hero=dict(code=self.hero(h)['heroClassCode'],name=b.hero_name,maxHealth=b.hero_max_health),enemy=dict(code={"forest":"goblin","crypt":"skeleton","haunted-manor":"orc","dragon-lair":"dragon"}[loc],name=b.enemy_name,maxHealth=b.enemy_max_health),outcome=b.outcome.name.lower(),events=[dict(round=e.round,type=e.event_type.name.lower(),source=e.source.name.lower(),target=e.target.name.lower(),amount=e.damage,targetHealthAfter=e.health_after) for e in b.events]),rewards=dict(experience=x,gold=g,loot=[self.item(i) for i in loot],levelsGained=l))
