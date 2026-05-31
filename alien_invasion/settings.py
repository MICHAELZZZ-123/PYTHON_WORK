class Settings:
    def __init__(self):
        self.screen_width=1000   #界面宽度
        self.screen_height=700  #界面高度
        self.bg_color=(225,225,225) #背景颜色
        self.caption="Alien Invasion 3" #标题
        self.hud_color=(30,30,30)   #血量显示颜色
        self.fps=60 #刷新率
        self.ship_speed_formula_a=4 #飞船速度公式参数
        self.ship_speed_formula_b=100
        self.ship_speed_max=3   #飞船限速
        self.ship_max_hp=100    #飞船最大血量
        self.ship_collision=-20 #飞船与外星飞船碰撞伤害
        self.defeat_reward_hp=3 #击毁一架外星飞船奖励血量
        self.miss=-30   #外星人突破底线伤害
        self.bullet_speed=5 #子弹发射速度
        self.bullet_damage=200  #初级子弹伤害
        self.alien_ship_speed=1 #外星飞船速度
        self.upgrade_width=50   #buff块宽度
        self.upgrade_height=50  #buff块高度
        self.laser_endurance_seconds=10 #激光buff持续时间
        self.rage_endurance_seconds=15  #射速buff持续时间