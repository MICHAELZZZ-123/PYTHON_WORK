#cd .\alien_invasion\
#.\/main.py
import sys
import pygame
import random
import settings
import hud
import enemies
from random_appearance import Laser, Rage, fluctuation
from ship import Ship
from bullet import Bullet
class AlienInvasion:
    def __init__(self):
        pygame.init()   #初始化pygame
        self.settings=settings.Settings()
        self.clock=pygame.time.Clock()
        self.screen=pygame.display.set_mode((self.settings.screen_width,self.settings.screen_height))
        pygame.display.set_caption(self.settings.caption)
        self.screen_rect=self.screen.get_rect()
        self.bullets=pygame.sprite.Group()
        self.enemies=pygame.sprite.Group()
        self.ship=Ship(self)    #创建飞船
        self.ship_hp=self.settings.ship_max_hp
        self.upgrades=pygame.sprite.Group()
        self.hud=hud.Hud(self)
        self.tick=0
        self.laser_expired=0
        self.rage_expired=0
    def run_game(self): #启动游戏
        while True: #下一帧
            self.compute()
            self.render()
            self.clock.tick(self.settings.fps)
            self.tick+=1
    def render(self):   #渲染下一帧
        self.screen.fill(self.settings.bg_color)
        self.ship.render()
        for enemy in self.enemies.sprites():
            enemy.render()
        for bullet in self.bullets.sprites():
            bullet.render()
        for upgrade in self.upgrades.sprites():
            upgrade.render()
        self.hud.render()
        pygame.display.flip()
    def compute(self):  #运行条件
        events=pygame.event.get()
        for event in events:
            if event.type==pygame.QUIT:
                sys.exit()
        self.ship.compute(events)
        self.enemies.add(*enemies.create_fleet(self))
        self.upgrades.add(*fluctuation(self))
        for enemy in self.enemies.sprites():
            enemy.compute()
        for bullet in self.bullets.sprites():
            bullet.compute()    #计算每个子弹位置
        for upgrade in self.upgrades.sprites():
            upgrade.compute()
        bullets_enemies_collisions=pygame.sprite.groupcollide(self.bullets,self.enemies,True,False)  
        ship_collisions=pygame.sprite.spritecollide(self.ship,self.enemies,True)
        upgrade_collisions=pygame.sprite.spritecollide(self.ship,self.upgrades,True)
        for bullet,_enemies in bullets_enemies_collisions.items():
            for enemy in _enemies:
                enemy.hp-=bullet.damage
                if enemy.hp<=0:
                    self.enemies.remove(enemy)
                    self.ship_hp+=self.settings.defeat_reward_hp
        for upgrade in upgrade_collisions:
            if isinstance(upgrade,Laser):
                self.laser_expired=self.tick+self.settings.laser_endurance_seconds*self.settings.fps
            elif isinstance(upgrade,Rage):
                self.rage_expired=self.tick+self.settings.rage_endurance_seconds*self.settings.fps
        self.ship_hp+=self.settings.ship_collision*len(ship_collisions)
        self.ship_hp=min(100,self.ship_hp)
        self.hud.compute()
        if self.ship_hp<=0:
            self.reset()
    def reset(self):
        self.enemies=pygame.sprite.Group()
        self.bullets=pygame.sprite.Group()
        self.upgrades=pygame.sprite.Group()
        self.ship=Ship(self)
        self.laser_expired=0
        self.rage_expired=0
        self.ship_hp=self.settings.ship_max_hp
ai=AlienInvasion()
ai.run_game()   #运行