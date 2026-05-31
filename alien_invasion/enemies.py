import pygame
import random
import math
from pygame.sprite import Sprite
class Alien(Sprite):
    def __init__(self,ai_game):
        super().__init__()
        self.ai_game=ai_game
        self.screen=ai_game.screen
        self.screen_rect=ai_game.screen.get_rect()
        self.image=pygame.transform.rotozoom(pygame.image.load('assets/alien_spaceship.png'),180,1.5)  
        self.rect=self.image.get_frect()
        self.x0=random.normalvariate(self.screen_rect.width/2,self.screen_rect.width/6)
        self.rect.midtop=(self.x0,0)
        self.direction=random.randint(-1,1)
        self.hp=self.ai_game.tick/60+100
    def compute(self):
        self.rect.y+=self.ai_game.settings.alien_ship_speed
        self.rect.x=self.x0+self.direction*(math.sin(self.rect.y/120)+1)*self.screen_rect.width/6
        if self.rect.top>self.ai_game.settings.screen_height:
            self.ai_game.ship_hp+=self.ai_game.settings.miss
        if self.rect.bottom<0 or self.rect.top>self.ai_game.settings.screen_height or self.rect.right<0 or self.rect.left>self.ai_game.settings.screen_width:
            self.ai_game.enemies.remove(self)
    def render(self):
        self.screen.blit(self.image,self.rect)
def create_fleet(ai_game):
    if random.randint(1,80)==1:
        return [Alien(ai_game)]
    else:
        return []