import pygame.font
class Hud:  #血量显示
    def __init__(self,ai_game):
        self.ai_game=ai_game
        self.font=pygame.font.SysFont(None,48)
    def compute(self):
        pass
    def render(self):
        score_str=str(self.ai_game.ship_hp)
        self.score_image=self.font.render(score_str,True,self.ai_game.settings.hud_color,self.ai_game.settings.bg_color)
        self.score_rect=self.score_image.get_rect()
        self.score_rect.right=self.ai_game.screen.get_rect().right-20
        self.score_rect.top=30
        self.ai_game.screen.blit(self.score_image,self.score_rect)