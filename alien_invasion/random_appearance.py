import pygame
from pygame.sprite import Sprite
import random
class Upgrade(Sprite):
    def __init__(self,ai_game,color,lifetime_seconds,x,y):
        super().__init__()
        self.ai_game=ai_game
        self.tick=0
        self.color=color
        self.lifetime=lifetime_seconds
        self.rect=pygame.Rect(0,0,self.ai_game.settings.upgrade_width,self.ai_game.settings.upgrade_height)
        self.rect.midtop=(x,y)
    def compute(self):
        self.tick+=1
        if self.tick==self.lifetime*60:
            self.ai_game.upgrades.remove(self)
    def render(self):
        if self.tick>=self.lifetime*60*0.7 and self.tick%20>=10:
            pass
        else:
            pygame.draw.rect(self.ai_game.screen,self.color,self.rect)
class Laser(Upgrade):
    def __init__(self, ai_game, x, y):
        super().__init__(ai_game, (50,50,100), 10, x, y)
class Rage(Upgrade):
    def __init__(self, ai_game, x, y):
        super().__init__(ai_game, (100,50,50), 15, x, y)
def fluctuation(ai_game):
    rand=random.randint(1,1200)
    if rand==1:
        return[Laser(ai_game,random.randint(0,ai_game.screen_rect.width),random.randint(0,ai_game.screen_rect.height))]    
    elif rand==2:
        return[Rage(ai_game,random.randint(0,ai_game.screen_rect.width),random.randint(0,ai_game.screen_rect.height))]
    else:
        return[]