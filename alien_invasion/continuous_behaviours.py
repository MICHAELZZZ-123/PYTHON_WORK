import pygame
class Continuous:   #连续行为
    def __init__(self):
        self.state=False    #连续行为是否执行
        self.t0=0   #连续行为持续时间
    def start(self):    #连续行为开始
        self.state=True
        self.t0=0
    def stop(self): #连续行为结束
        self.state=False
    def tick(self): #连续行为持续时间计时
        if self.state:
            self.t0+=1
class Movement(Continuous): #上下左右（动作）
    def __init__(self,ai_game,direction):   #传入方向
        super().__init__()
        self.direction=direction
        self.ai_game=ai_game
    def compute(self,events):
        self.tick()
        for event in events:
            if event.type==pygame.KEYDOWN:  #处理事件：按键按下连续行为开始计时
                if self.direction=='down' and event.key==pygame.K_s:
                    self.start()
                elif self.direction=='up' and event.key==pygame.K_w:
                    self.start()
                elif self.direction=='left' and event.key==pygame.K_a:
                    self.start()
                elif self.direction=='right' and event.key==pygame.K_d:
                    self.start()
            elif event.type==pygame.KEYUP:  #处理事件：按键松开连续行为停止计时
                if self.direction=='down' and event.key==pygame.K_s:
                    self.stop()
                elif self.direction=='up' and event.key==pygame.K_w:
                    self.stop()
                elif self.direction=='left' and event.key==pygame.K_a:
                    self.stop()
                elif self.direction=='right' and event.key==pygame.K_d:
                    self.stop()
    def fspeed(self):   #速度计算
        if self.state:
            if self.direction=='down' and self.ai_game.ship.rect.bottom<self.ai_game.ship.screen_rect.bottom:
                return min(self.ai_game.settings.ship_speed_formula_a**(self.t0/self.ai_game.settings.ship_speed_formula_b),self.ai_game.settings.ship_speed_max)
            elif self.direction=='up' and self.ai_game.ship.rect.top>0:
                return min(self.ai_game.settings.ship_speed_formula_a**(self.t0/self.ai_game.settings.ship_speed_formula_b),self.ai_game.settings.ship_speed_max)
            elif self.direction=='left' and self.ai_game.ship.rect.left>0:
                return min(self.ai_game.settings.ship_speed_formula_a**(self.t0/self.ai_game.settings.ship_speed_formula_b),self.ai_game.settings.ship_speed_max)
            elif self.direction=='right' and self.ai_game.ship.rect.right<self.ai_game.ship.screen_rect.right:
                return min(self.ai_game.settings.ship_speed_formula_a**(self.t0/self.ai_game.settings.ship_speed_formula_b),self.ai_game.settings.ship_speed_max)
            else:
                return 0
        else:
            return 0