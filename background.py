import pygame
import random
import time
from PIL import Image


class Map:##########################MAP
    def __init__(self,ground,small_map,music,ladders,type_of_monster,number_of_monster):
        self.ground = ground
        self.groundlist = []
        self.small_map = "maplethings/maps/" + small_map + ".jpg"
        self.music="maplethings/music/"+music
        self.ladders=ladders
        self.ladderlist =[]
        self.type_of_monster = type_of_monster
        self.number_of_monster = number_of_monster
        self.all_monster_list = []
        self.all_monster_dict = dict()
        self.i = 0

    def groundlist_make(self):
        for ground in self.ground:
            self.groundlist.append(ground[2]-68)

    def ladderlist_make(self):
        for ladder in self.ladders:
            self.ladderlist.append(ladder[0])

    def make_copies(self):
        if len(self.all_monster_dict) < self.number_of_monster:
            num = random.randint(0, len(self.type_of_monster) - 1)
            old_monster = self.type_of_monster[num]
            new_monster = old_monster + str(self.i)
            self.all_monster_list.append(new_monster)
            self.all_monster_dict[new_monster] = Monster(old_monster,dict_monster[old_monster].hp, dict_monster[old_monster].width, dict_monster[old_monster].height, dict_monster[old_monster].vel, dict_monster[old_monster].walkRight, dict_monster[old_monster].walkLeft, dict_monster[old_monster].standRight, dict_monster[old_monster].standLeft, dict_monster[old_monster].injuredRight, dict_monster[old_monster].injuredLeft, dict_monster[old_monster].dieRight, dict_monster[old_monster].dieLeft, dict_monster[old_monster].frames, 1)
            self.i += 1

    def check_for_death_monsters(self):
        if int(time.time() % 10) == 0:
            if len(currect_map.all_monster_list) < currect_map.number_of_monster:
                currect_map.make_copies()
        for monster_name in list(self.all_monster_list):
            monster = self.all_monster_dict[monster_name]
            if not monster.alive:
                if monster.walkCount == len(monster.dieLeft) * monster.frames:
                    self.all_monster_list.remove(monster_name)
                    del self.all_monster_dict[monster_name]

ground_map_1=[[32,1250,608,4],[254,325,545,1],[83,195,488,1],[83,195,431,1],[260,1250,365,3],[323,406,305,1],[170,280,245,1],[170,280,185,1],[356,1250,128,3],[400,491,56,0]]

currect_map=Map(ground_map_1,"1","",[[597,300,502],[970,63,262]],["Snail","Blue Snail","Red Snail"],10)


class Monster():###############################MONSTER
    def __init__(self,name,hp,width,height,vel,walkRight,walkLeft,standRight,standLeft,injuredRight,injuredLeft,dieRight,dieLeft,frames,real):
        self.name = name
        self.random_number=random.randint(0,len(currect_map.ground)-1)
        self.position = currect_map.ground[self.random_number]
        while self.position[3] == 0:
            self.random_number = random.randint(0, len(currect_map.ground) - 1)
            self.position = currect_map.ground[self.random_number]
        self.alive = True
        self.direction = "right"
        self.hp = hp
        self.full_hp = hp
        self.width = width
        self.height = height
        self.path = [self.position[0], self.position[1]]
        self.x = random.randint(self.path[0], self.path[1])
        self.y = self.position[2] - self.height
        self.vel = vel
        self.walkCount = 0
        self.walkRight = walkRight
        self.walkLeft = walkLeft
        self.standRight = standRight
        self.standLeft= standLeft
        self.injuredRight = injuredRight
        self.injuredLeft = injuredLeft
        self.dieRight = dieRight
        self.dieLeft = dieLeft
        self.frames = frames
        self.action_type = random.choice(["move_right","move_left","stand_left","stand_right"])
        self.time = time.time()
        self.hit_box = [self.x , self.y , self.width , self.height]
        self.injured_left = False
        self.injured_right = False
        self.attack_mod = False
        self.time_attack_mod = time.time()
        self.i = 0
        if real == 1:
            currect_map.ground[self.random_number][3] -=1

    def is_injured(self,side):
        self.hp -=1
        self.time = time.time()+0.5
        self.attack_mod = True
        self.time_attack_mod = time.time() + 30
        if side =="right":
            self.injured_right = True
            self.injured_left = False
        elif side =="left":
            self.injured_left = True
            self.injured_right = False

    def setting_for_monster(self,win,x,y,height):
        self.draw(win)

        self.reHitBox()
        if self.attack_mod and self.alive:
            self.attack(x, y + height, win)
            name_tag = pygame.Surface((len(self.name)*8, 20))
            name_tag.set_alpha(150)
            name_tag.fill((0, 0, 0))
            win.blit(name_tag, (self.x, self.y + self.height + 5))
            font = pygame.font.SysFont( 'arial', 15)
            text = font.render(self.name, 1, (255, 255, 255))
            win.blit(text, (self.x - len(self.name)//2 , self.y + self.height + 5))


            pygame.draw.rect(win, (0, 0, 0), [self.x - 6, self.y - 16, self.width + 12, 10])
            pygame.draw.rect(win, (50, 205, 50), [self.x - 5, self.y - 15, self.width + 10 - ((self.width + 10) * (1 - self.hp / self.full_hp)), 8])
            pygame.draw.rect(win, (255, 255, 255), [self.x - 5, self.y - 15, self.width + 10, 8], 1)




    def reHitBox(self):
        self.hit_box[0]=round(self.x)
        self.hit_box[1]=round(self.y)

    def move(self):
        if time.time() > self.time_attack_mod:
            self.attack_mod = False
        if not self.injured_left and not self.injured_right and not self.attack_mod:
            if self.action_type == "move_right":
                if self.x < self.path[1]:
                    self.x += self.vel
                else:
                    self.x = self.path[1] - 5
                    self.action_type =random.choice(["stand_right","move_left"])
            elif self.action_type == "move_left":
                if self.x > self.path[0]:
                    self.x -= self.vel
                else:
                    self.x = self.path[0] + 5
                    self.action_type = random.choice(["stand_left","move_right"])

    def clear_position(self,tuple):
        self.y = self.position[2]-tuple[1]

    def animation (self,direction,win,action,frame=1,walkcount=0):
        self.direction = direction
        if self.walkCount >= len(action) * frame:
            self.walkCount = walkcount
        win.blit(action[self.walkCount // frame][0], (self.x, self.y))
        self.clear_position(action[self.walkCount // frame][1])
        self.walkCount += 1

    def attack(self,x,ground,win):
        if not self.injured_left and not self.injured_right:
            if self.direction == "right":
                neg = 1
                self.animation("right", win, self.walkRight, self.frames)

            elif self.direction == "left":
                neg = -1
                self.animation("left", win, self.walkLeft, self.frames)
            if abs(self.x - (x-100)) < 5:
                self.direction = "right"
            elif abs(self.x - (x+100)) < 5:
                self.direction = "left"
            if self.x < self.position[0]:
                self.x = self.position[0]
                self.direction ="right"
            elif self.x>self.position[1]:
                self.x = self.position[1]
                self.direction = "left"
            self.x += self.vel * neg


    def draw(self,win):
        if time.time() > self.time and not self.injured_right and not self.injured_left and self.alive and not self.attack_mod:
            self.action_type = random.choice(["move_right","move_left","stand_right","stand_left"])
            time_seconds = random.randint(3, 7)
            self.time = time.time()+time_seconds
            self.walkCount = 0

        self.move()
        if self.alive:
            if not self.injured_left and not self.injured_right:
                if not self.attack_mod:
                    if self.action_type == "move_right":
                        self.animation("right",win,self.walkRight,self.frames)

                    if self.action_type == "move_left":
                        self.animation("left",win,self.walkLeft,self.frames)

                    if self.action_type == "stand_right":
                        self.animation("right",win,self.standRight,self.frames)

                    if self.action_type == "stand_left":
                        self.animation("left",win,self.standLeft,self.frames)

            elif self.injured_right:
                self.animation("right",win,self.injuredRight,self.frames)
                if self.time >time.time() +0.25 and self.x > self.path[0]:
                    self.x -= 1
                if time.time() > self.time:
                    self.injured_right = False


            elif self.injured_left:
                self.animation("left",win,self.injuredLeft,self.frames)
                if self.time > time.time() +0.25 and self.x < self.path[1]:
                    self.x += 1
                if time.time() > self.time:
                    self.injured_left = False

        elif not self.alive:

            if self.walkCount < len(self.dieLeft) * self.frames:
                if self.direction == "right":
                    win.blit(self.dieRight[self.walkCount // self.frames][0], (self.x, self.y))
                    self.clear_position(self.dieRight[self.walkCount // self.frames][1])
                    self.walkCount += 1

                elif self.direction == "left":
                    win.blit(self.dieLeft[self.walkCount // self.frames][0], (self.x, self.y))
                    self.clear_position(self.dieLeft[self.walkCount // self.frames][1])
                    self.walkCount += 1








def movement(side, monster,action, number):
    list = []
    path = "maplethings" + "\\" + "monster" + "\\" + side + "\\" + monster + "\\" + action + "_"
    for i in range(number):
        im = Image.open(path + str(i) + ".png")
        list.append([pygame.image.load(path + str(i) + ".png"),im.size])
    return list

def manual_photos(side, monster,action, number):
    list = []
    path = "maplethings" + "\\" + "monster" + "\\" + side + "\\" + monster + "\\" + action + "_"
    for i in number:
        im = Image.open(path + str(i) + ".png")
        list.append([pygame.image.load(path + str(i) + ".png"),im.size])
    return list



#Monsters:



walkRight_snail = movement("right","snail","move",5) + manual_photos("right","snail","move",[4,3,2,1])
standRight_snail = movement("right","snail","stand",1)
injuredRight_snail = movement("right","snail","hit1",1)
dieRight_snail = movement("right","snail","die1",9)

walkLeft_snail = movement("left","snail","move",5) + manual_photos("left","snail","move",[4,3,2,1])
standLeft_snail = movement("left","snail","stand",1)
injuredLeft_snail = movement("left","snail","hit1",1)
dieLeft_snail = movement("left","snail","die1",9)

walkRight_blue_snail = movement("right","blue snail","move",3) + manual_photos("right","blue snail","move",[2,1])
standRight_blue_snail = movement("right","blue snail","stand",1)
injuredRight_blue_snail = movement("right","blue snail","hit1",1)
dieRight_blue_snail = movement("right","blue snail","die1",3)

walkLeft_blue_snail = movement("left","blue snail","move",3) + manual_photos("left","blue snail","move",[2,1])
standLeft_blue_snail = movement("left","blue snail","stand",1)
injuredLeft_blue_snail = movement("left","blue snail","hit1",1)
dieLeft_blue_snail = movement("left","blue snail","die1",3)

walkRight_red_snail = movement("right","red snail","move",3) + manual_photos("right","red snail","move",[2,1])
standRight_red_snail = movement("right","red snail","stand",1)
injuredRight_red_snail = movement("right","red snail","hit1",1)
dieRight_red_snail = movement("right","red snail","die1",3)

walkLeft_red_snail = movement("left","red snail","move",3) + manual_photos("left","red snail","move",[2,1])
standLeft_red_snail = movement("left","red snail","stand",1)
injuredLeft_red_snail = movement("left","red snail","hit1",1)
dieLeft_red_snail = movement("left","red snail","die1",3)

dict_monster = {"Snail":Monster("Snail",8,35,28,0.8,walkRight_snail,walkLeft_snail,standRight_snail,standLeft_snail,injuredRight_snail,injuredLeft_snail,dieRight_snail,dieLeft_snail,20,0)
              ,"Blue Snail":Monster("Blue Snail",15,35,34,1,walkRight_blue_snail,walkLeft_blue_snail,standRight_blue_snail,standLeft_blue_snail,injuredRight_blue_snail,injuredLeft_blue_snail,dieRight_blue_snail,dieLeft_blue_snail,20,0)
              ,"Red Snail":Monster("Red Snail",45,35,34,1,walkRight_red_snail,walkLeft_red_snail,standRight_red_snail,standLeft_red_snail,injuredRight_red_snail,injuredLeft_red_snail,dieRight_red_snail,dieLeft_red_snail,20,0)}

currect_map.groundlist_make()
currect_map.ladderlist_make()

while len(currect_map.all_monster_list) < currect_map.number_of_monster:
    currect_map.make_copies()






