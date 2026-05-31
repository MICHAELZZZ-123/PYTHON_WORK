import pygame
from pygame.sprite import Sprite
class Bullet(Sprite):   #创建子弹类
    def __init__(self, ai_game,direction='up',type=0):
        super().__init__()
        self.ai_game=ai_game
        self.screen=ai_game.screen
        self.direction=direction    #确定子弹方向
        self.type=type
        self.damage=50 if self.type==0 else 2000
        self.current_ship_y_speed=self.ai_game.ship.down.fspeed()-self.ai_game.ship.up.fspeed()
        self.current_ship_x_speed=self.ai_game.ship.right.fspeed()-self.ai_game.ship.left.fspeed()
        path='assets/bullet.png' if self.type ==0 else 'assets/laserBullet.png'
        scale=0.6 if self.type==0 else 0.4
        if self.direction=="up":
            self.image=pygame.transform.rotozoom(pygame.image.load(path),0,scale)  #导入子弹图片并改变大小
        if self.direction=="left":
            self.image=pygame.transform.rotozoom(pygame.image.load(path),90,scale)
        if self.direction=="right":
            self.image=pygame.transform.rotozoom(pygame.image.load(path),-90,scale)
        self.rect=self.image.get_frect()
        self.rect.midtop=self.ai_game.ship.rect.midtop  #确定子弹初始位置
    def compute(self):  #计算子弹下一帧位置
        if self.direction=="up":
            self.rect.y-=self.ai_game.settings.bullet_speed
            self.rect.y+=self.current_ship_y_speed
            self.rect.x+=self.current_ship_x_speed
        if self.direction=="left":
            self.rect.x-=self.ai_game.settings.bullet_speed
            self.rect.y+=self.current_ship_y_speed
            self.rect.x+=self.current_ship_x_speed
        if self.direction=="right":
            self.rect.x+=self.ai_game.settings.bullet_speed
            self.rect.y+=self.current_ship_y_speed
            self.rect.x+=self.current_ship_x_speed
        if self.rect.bottom<0 or self.rect.top>self.ai_game.settings.screen_height or self.rect.right<0 or self.rect.left>self.ai_game.settings.screen_width:
            self.ai_game.bullets.remove(self)   #删除出界子弹
    def render(self):   #渲染子弹
        self.screen.blit(self.image,self.rect)