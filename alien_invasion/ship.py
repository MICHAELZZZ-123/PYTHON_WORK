import pygame
from bullet import Bullet
from continuous_behaviours import Movement
class Ship(pygame.sprite.Sprite):
    def __init__(self,ai_game):
        super().__init__()  #传入设定
        self.ai_game=ai_game
        self.screen=ai_game.screen
        self.screen_rect=ai_game.screen.get_rect()
        self.image=pygame.transform.rotozoom(pygame.image.load('assets/ship.png'),0,0.5)  #载入图片并改变图片尺寸
        self.rect=self.image.get_frect()
        self.rect.midbottom=self.screen_rect.midbottom  #确定飞船初始位置
        self.left=Movement(ai_game,"left")
        self.right=Movement(ai_game,"right")
        self.up=Movement(ai_game,"up")
        self.down=Movement(ai_game,"down")
        #判定是否连续开火
        self.is_firing=False
        self.fire_time=0
    def fspeed(self,t): #单方向速度计算公式
        return min(self.ai_game.settings.ship_speed_formula_a**(t/self.ai_game.settings.ship_speed_formula_b),self.ai_game.settings.ship_speed_max)
    def render(self):   #重新渲染
        self.screen.blit(self.image,self.rect)
    def compute(self,events):
        self.up.compute(events)
        self.down.compute(events)
        self.left.compute(events)
        self.right.compute(events)
        #wasd控制上下左右
        for event in events:    #处理按键事件
            #开火键按下
            if event.type==pygame.KEYDOWN and event.key==pygame.K_SPACE:
                self.is_firing=True
            if event.type==pygame.KEYDOWN and event.key==pygame.K_q:
                self.ai_game.bullets.add(Bullet(self.ai_game,'left',1 if self.ai_game.laser_expired>=self.ai_game.tick else 0))
            if event.type==pygame.KEYDOWN and event.key==pygame.K_e:
                self.ai_game.bullets.add(Bullet(self.ai_game,'right',1 if self.ai_game.laser_expired>=self.ai_game.tick else 0))
            #开火键松开
            if event.type==pygame.KEYUP and event.key==pygame.K_SPACE:
                self.is_firing=False
        #判定上下左右移动，按住一直移动，速度随时间增加且有上限
        self.rect.y-=self.up.fspeed()
        self.rect.y+=self.down.fspeed()
        self.rect.x-=self.left.fspeed()
        self.rect.x+=self.right.fspeed()
        if self.is_firing:  #开火
            self.fire_time+=1   #计数求开火间隔
            if self.fire_time==8 if self.ai_game.rage_expired<self.ai_game.tick else 2:
                self.ai_game.bullets.add(Bullet(self.ai_game,type=1 if self.ai_game.laser_expired>=self.ai_game.tick else 0))   #添加子弹
                self.fire_time=0