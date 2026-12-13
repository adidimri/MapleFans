import pygame
import background
import random
import time
from PIL import Image

class Hero:
    def __init__(self, x, y, width, height,vel,sex,clothes,face):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.vel = vel
        self.jumpCount = 17
        self.left_walk = False
        self.right_walk = False
        self.left_stand = False
        self.right_stand = True
        self.not_move = False
        self.jump_left = False
        self.jump_right = False
        self.middle_jump_left = False
        self.middle_jump_right = False
        self.falling = False
        self.hit_right = False
        self.hit_left = False
        self.alert_left = False
        self.alert_right = False
        self.time_alert = 0.0
        self.injured_right = False
        self.injured_left = False
        self.climb = False
        self.prone_left = False
        self.prone_right = False
        self.stand = 0
        self.number = 0
        self.time = time.time()
        self.ground = [background.currect_map.ground[0][0], background.currect_map.ground[0][1], background.currect_map.ground[0][2] - self.height]
        self.ladder = [None,None,None]
        self.walkCount = 0
        self.sex = sex
        self.clothes = clothes
        self.face = face
        self.hit_box = [self.x , self.y , self.width , self.height]
        self.weapon_box = [None, None, 50 + self.width//2, (self.height*3)//4]

        self.walkRight_image = []
        self.standRight_image = []
        self.jumpRight_image = []
        self.proneRight_image = []
        self.proneRight_hit_image = []
        self.alertRight_image = []
        self.flyRight_image = []
        self.stab1Right_image = []
        self.stab2Right_image = []
        self.swing1Right_image = []
        self.swing2Right_image = []
        self.swing3Right_image = []
        self.all_attacks_Right = []


        self.walkLeft_image = []
        self.standLeft_image = []
        self.jumpLeft_image = []
        self.proneLeft_image = []
        self.proneLeft_hit_image = []
        self.alertLeft_image = []
        self.flyLeft_image = []
        self.stab1Left_image = []
        self.stab2Left_image = []
        self.swing1Left_image = []
        self.swing2Left_image = []
        self.swing3Left_image = []
        self.all_attacks_Left = []

        self.ladder_image = []


    def update_ground(self,ground):
        self.ground = [background.currect_map.ground[ground][0], background.currect_map.ground[ground][1], background.currect_map.ground[ground][2] - self.height]

    def re_hit_box_and_keep_on_map(self):
        self.hit_box[0] = self.x
        self.hit_box[1] = self.y
        if self.x < 20:
            self.x = 20
        if self.x > 1220:
            self.x = 1220

    def climbLadder(self,neg):
        if not self.climb:
            for ladder in background.currect_map.ladderlist:
                if abs(self.x - ladder) < 15:
                    index = background.currect_map.ladderlist.index(ladder)
                    if background.currect_map.ladders[index][1]-5 <= self.y <= background.currect_map.ladders[index][2]:
                        self.x = ladder
                        self.climb = True
                        self.ladder[0] = background.currect_map.ladders[index][1]
                        self.ladder[1] = background.currect_map.ladders[index][2]
                        self.ladder[2] = background.currect_map.ladders[index][0]
        if self.climb:
            self.jump_right = self.jump_left = self.falling = False
            if self.ladder[0] <= self.y <=  self.ladder[1]:
                self.walkCount += 1
                self.y -= self.vel * neg
                self.x = self.ladder[2]
            else:
                self.climb = False
                self.falling = True

    def animation (self,win,action,frame=1,walkcount=0):
        if self.walkCount >= len(action) * frame:
            self.walkCount = walkcount
        win.blit(action[self.walkCount // frame], (self.x, self.y))
        self.walkCount += 1

    def movement(self, side, action, number):
        list = []
        path = "maplethings" + "\\" + "characters" + "\\" + side + "\\" + self.sex + "\\" + self.clothes + "\\" + self.face + "\\" + "0" + "\\" + action + "_"
        for i in range(number):
            list.append(pygame.image.load(path + str(i) + ".png"))
        return list

    def manual_photos(self, side,action,number):
        list = []
        path = "maplethings" + "\\" + "characters" + "\\" + side + "\\" + self.sex + "\\" + self.clothes + "\\" + self.face + "\\" + "0" + "\\" + action + "_"
        for i in number:
            list.append(pygame.image.load(path + str(i) + ".png"))
        return list

    def create_char(self):
        self.walkRight_image = self.movement("right","walk1",4) + self.manual_photos("right","walk1",[2])
        self.standRight_image = self.movement("right","stand1",3) + self.manual_photos("right","stand1",[1])
        self.jumpRight_image = self.movement("right","jump",1)
        self.proneRight_image = self.movement("right","prone",2)
        self.proneRight_hit_image = self.movement("right","proneStab",2)
        self.alertRight_image = self.movement("right", "alert", 4)
        self.flyRight_image = self.movement("right","fly",2)
        self.swing1Right_image = self.movement("right","swingO1",3)
        self.swing2Right_image = self.movement("right","swingO2",3)
        self.swing3Right_image = self.movement("right","swingO3",3)
        self.stab1Right_image = self.movement("right","stabO1",2)
        self.stab2Right_image = self.movement("right","stabO2",2)
        self.all_attacks_Right = [self.swing1Right_image,self.swing2Right_image,self.swing3Right_image,self.stab1Right_image,self.stab2Right_image]

        self.walkLeft_image = self.movement("left","walk1",4) + self.manual_photos("left","walk1",[2])
        self.standLeft_image = self.movement("left","stand1",3) + self.manual_photos("left","stand1",[1])
        self.jumpLeft_image = self.movement("left","jump",1)
        self.proneLeft_image = self.movement("left","prone",2)
        self.proneLeft_hit_image = self.movement("left", "proneStab",2)
        self.alertLeft_image = self.movement("left", "alert", 4)
        self.flyLeft_image = self.movement("left", "fly", 2)
        self.swing1Left_image = self.movement("left", "swingO1", 3)
        self.swing2Left_image = self.movement("left", "swingO2", 3)
        self.swing3Left_image = self.movement("left", "swingO3", 3)
        self.stab1Left_image = self.movement("left", "stabO1", 2)
        self.stab2Left_image = self.movement("left", "stabO2", 2)
        self.all_attacks_Left = [self.swing1Left_image,self.swing2Left_image,self.swing3Left_image,self.stab1Left_image,self.stab2Left_image]

        self.ladder_image = [pygame.image.load(r"maplethings\characters\left\male\regular\ladder\1.png"),pygame.image.load(r"maplethings\characters\left\male\regular\ladder\2.png")]




    def draw(self,win):
        if not self.injured_left and not self.injured_right:
            if not self.climb:
                if not self.hit_left and not self.hit_right:
                    if not self.jump_left and not self.jump_right:
                        if not self.falling:
                            if not self.prone_left and not self.prone_right:
                                if not self.right_walk and not self.left_walk:
                                    if not self.alert_right and not self.alert_left:
                                        if self.left_stand:
                                           self.animation(win,self.standLeft_image,30)
                                        elif self.right_stand:
                                           self.animation(win,self.standRight_image,30)

                                    elif self.alert_right:
                                        self.animation(win,self.alertRight_image,20)

                                    elif self.alert_left:
                                        self.animation(win,self.alertLeft_image,20)


                                elif self.right_walk:
                                    self.animation(win,self.walkRight_image,9,10)

                                elif self.left_walk:
                                    self.animation(win,self.walkLeft_image,9,10)

                            elif self.prone_left:
                                self.animation(win,self.proneLeft_image,30)
                            elif self.prone_right:
                                self.animation(win,self.proneRight_image,30)

                        if self.falling:
                            if self.right_walk or self.right_stand:
                                self.animation(win, self.jumpRight_image)
                            if self.left_walk or self.left_stand:
                                self.animation(win, self.jumpLeft_image)


                    elif self.jump_left or self.jump_right:
                        if self.right_walk or self.right_stand:
                            self.animation(win, self.jumpRight_image)
                        elif self.left_walk or self.left_stand:
                            self.animation(win, self.jumpLeft_image)


                elif self.hit_right:
                    if self.walkCount == 1:
                        self.number = random.randint(0, 4)
                    if self.number < 3:
                        self.animation(win, self.all_attacks_Right[self.number], 13)
                    elif self.number >= 3:
                        self.animation(win, self.all_attacks_Right[self.number], 26)

                elif self.hit_left:
                    if self.walkCount == 1:
                        self.number = random.randint(0, 4)

                    if self.number < 3:
                        self.animation(win, self.all_attacks_Left[self.number], 13)

                    elif self.number == 3:
                        self.animation(win, self.all_attacks_Left[self.number], 26)


                    elif self.number == 4:
                        self.animation(win, self.all_attacks_Left[self.number], 26)







            elif self.climb:
                if self.walkCount >= len(self.ladder_image) * 15:
                    self.walkCount = 0
                win.blit(self.ladder_image[self.walkCount // 15], (self.x, self.y))




        elif self.injured_right:
            self.animation(win,self.injured_right,30)

        elif self.injured_left:
            self.animation(win,self.injured_left,30)




