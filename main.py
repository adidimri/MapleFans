
import os
# Relative asset paths (maplethings\...) need the project folder as the working directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import time
from PIL import Image

import background
import hero
import math


os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
msg = 'https://maplestory.nexon.net/'
print("All credits go to NEXON Korea Corporation and NEXON America Inc.")
print("For the real game:", msg)

import pygame
from pygame.locals import *

pygame.init()
pygame.display.set_caption("Maple Story")
clock = pygame.time.Clock()

currect_map = background.currect_map


player = hero.Hero(60,540,49,72,2,"male","regular","default")
player.create_char()

win = pygame.display.set_mode((1280, 720))
run = True

bg = pygame.image.load(currect_map.small_map)

def redrawGameWindow():
    win.blit(bg, (0, 0))
    for monster_name in currect_map.all_monster_list:
        monster= currect_map.all_monster_dict[monster_name]
        monster.setting_for_monster(win,player.x,player.y,player.height)


        #pygame.draw.rect(win, (0, 0, 255), monster.hit_box, 2)
    player.draw(win)

    #pygame.draw.rect(win,(255,0,0),player.hit_box,2)
    #if player.hit_left or player.hit_right:
        #pygame.draw.rect(win, (0, 255, 0), player.weapon_box, 2)
    pygame.display.update()


while run:

    currect_map.check_for_death_monsters()


    clock.tick(60) #chose the fps

    player.re_hit_box_and_keep_on_map()

    for event in pygame.event.get():    #all the events
        if event.type == pygame.QUIT:
            print("Exit 1")
            run = False


    keys = pygame.key.get_pressed() #keys



    if keys[pygame.K_ESCAPE]:
        print("Exit 2")
        run = False



    if not player.hit_right and not player.hit_left:

        if keys[pygame.K_UP]:  #####################################################UP
            for ladder in background.currect_map.ladderlist:
                if abs(player.x - ladder) < 15:
                    index = background.currect_map.ladderlist.index(ladder)
                    player.climbLadder(1)


        if not player.jump_left and not player.jump_right and not player.falling:
            
            if keys[pygame.K_DOWN]: #####################################################DOWN
                if not player.climb:
                    if player.right_stand:
                        player.prone_right = True
                        player.prone_left = False
                    elif player.left_stand:
                        player.prone_left = True
                        player.prone_right = False
                player.climbLadder(-1)

        if not player.climb:
            if not keys[pygame.K_DOWN]:
                if player.prone_right:
                    player.prone_right = False
                    player.right_walk = False
                    player.right_stand = True
                elif player.prone_left:
                    player.prone_left = False
                    player.left_walk = False
                    player.left_stand = True

            if not player.falling:
                if keys[pygame.K_LALT] or keys[pygame.K_RALT]: #####################################################LEFT ALT
                    if not player.prone_left and not player.prone_right:
                            if player.right_walk or player.right_stand:
                                player.jump_right= True
                                player.jump_left = False
                            elif player.left_walk or player.left_stand:
                                player.jump_right = False
                                player.jump_left = True
                            player.walkCount = 0
                    if player.prone_left or player.prone_right:
                        player.falling = True


            if player.jump_left or player.jump_right: #####################################################JUMPING
                if player.right_stand or player.left_stand:
                    player.not_move = True
                if player.jumpCount >= 0:
                    player.y -= round((player.jumpCount ** 2) * 0.05)
                    player.jumpCount -= 1
                    if player.jump_left:
                        if not keys[pygame.K_LEFT]:
                            if keys[pygame.K_RIGHT]:
                                player.left_stand = False
                                player.left_walk = False
                                player.right_walk = True
                                if player.jump_left:
                                    if not player.not_move:
                                        player.x -= player.vel//2
                                elif player.jump_right:
                                    if not player.not_move:
                                        player.x += player.vel
                        if keys[pygame.K_LEFT]:
                            player.right_stand = False
                            player.right_walk = False
                            player.left_walk = True
                            if player.jump_left:
                                if not player.not_move:
                                    player.x -= player.vel
                            elif player.jump_right:
                                if not player.not_move:
                                    player.x += player.vel // 2

                    elif player.jump_right:
                        if keys[pygame.K_RIGHT]:
                            player.left_stand = False
                            player.left_walk = False
                            player.right_walk = True
                            if player.jump_left:
                                if not player.not_move:
                                    player.x -= player.vel // 2
                            elif player.jump_right:
                                if not player.not_move:
                                    player.x += player.vel
                        if not keys[pygame.K_RIGHT]:
                            if keys[pygame.K_LEFT]:
                                player.right_stand = False
                                player.right_walk = False
                                player.left_walk = True
                                if player.jump_left:
                                    if not player.not_move:
                                        player.x -= player.vel
                                elif player.jump_right:
                                    if not player.not_move:
                                        player.x += player.vel // 2
                if player.jumpCount < 0:
                    player.falling = True
                    if player.jump_right:
                        player.middle_jump_left = False
                        player.middle_jump_right = True
                    elif player.jump_left:
                        player.middle_jump_right = False
                        player.middle_jump_left = True
                    player.jump_right = False
                    player.jump_left = False
                    player.jumpCount = 17


            if not player.jump_left and not player.jump_right and not player.climb and player.falling: #####################################################FALLING
                if player.middle_jump_right:
                    if not keys[pygame.K_RIGHT]:
                        if keys[pygame.K_LEFT]:
                            player.right_stand = False
                            player.right_walk = False
                            player.left_walk = True
                            if not player.not_move:
                                player.x += player.vel//2
                    if keys[pygame.K_RIGHT]:
                        player.left_stand = False
                        player.left_walk = False
                        player.right_walk = True
                        if not player.not_move:
                            player.x += player.vel

                elif player.middle_jump_left:

                    if keys[pygame.K_LEFT]:
                        player.right_stand = False
                        player.right_walk = False
                        player.left_walk = True
                        if not player.not_move:
                            player.x -= player.vel

                    if not keys[pygame.K_LEFT]:
                        if keys[pygame.K_RIGHT]:
                            player.left_stand = False
                            player.left_walk = False
                            player.right_walk = True
                            if not player.not_move:
                                player.x -= player.vel//2

                for ground in currect_map.groundlist:
                    index = currect_map.groundlist.index(ground)
                    if abs(player.y - ground) < 15  and currect_map.ground[index][0]-player.width <= player.x <=  currect_map.ground[index][1]:
                        player.falling = False
                        player.y = ground
                        player.jumpCount = 17
                        player.ground[0] = currect_map.ground[index][0]
                        player.ground[1] = currect_map.ground[index][1]
                        player.middle_jump_left = False
                        player.middle_jump_right = False
                        player.not_move = False
                        break
                if player.falling:
                    player.y += round(((player.jumpCount - 17) ** 2) * 0.04)
                    player.jumpCount += 1

            if not player.jump_left and not player.jump_right:
                if not player.falling:
                    if player.x < player.ground[0] - player.width or player.x > player.ground[1]:
                        if player.right_walk or player.right_stand:
                            player.middle_jump_left = False
                            player.middle_jump_right = True
                        elif player.left_walk or player.left_stand:
                            player.middle_jump_right = False
                            player.middle_jump_left = True
                        player.falling = True

                    if player.y not in currect_map.groundlist:
                        for ground in currect_map.groundlist:
                            index = currect_map.groundlist.index(ground)
                            if abs(player.y - ground) < 15 and currect_map.ground[index][0] - player.width <= player.x <=currect_map.ground[index][1]:
                                player.y = ground





            if not player.jump_left and not player.jump_right and not player.falling:


                    if keys[pygame.K_RIGHT]: #####################################################RIGHT
                        if player.alert_left:
                            player.alert_right = True
                            player.alert_left = False
                        player.prone_left = player.prone_right = False


                        player.prone_right = False
                        player.x += player.vel
                        player.right_walk = True
                        player.left_walk= False
                        player.right_stand = False
                        player.left_stand = False



                    elif keys[pygame.K_LEFT]: #####################################################LEFT
                        if player.alert_right:
                            player.alert_right = False
                            player.alert_left = True

                        player.prone_left = player.prone_right = False


                        player.prone_left = False
                        player.x -= player.vel
                        player.right_walk = False
                        player.left_walk = True
                        player.right_stand = False
                        player.left_stand = False


                    elif not keys[pygame.K_LEFT] and not keys[pygame.K_RIGHT]: #####################################################ELSE

                        if player.right_walk :
                            player.right_stand = True
                            player.right_walk = False
                        if player.left_walk :
                            player.left_stand = True
                            player.left_walk = False

    if keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]:
        player.time = time.time() + 0.8
        if player.right_walk or player.right_stand or player.jump_right or player.alert_right:
            text = "left"
        else:
            text = "right"
        if player.left_walk or player.left_stand or player.alert_left:
            player.weapon_box[0] = player.x - 50
            player.weapon_box[1] = player.y + player.height//4
            player.hit_left = True

        elif player.right_walk or player.right_stand or player.alert_right:
            player.weapon_box[0] = player.x + player.width//2
            player.weapon_box[1] = player.y + player.height // 4
            player.hit_right = True

        for monster_name in currect_map.all_monster_list:
            monster = currect_map.all_monster_dict[monster_name]
            if monster.alive:
                x = monster.hit_box[0]
                y = monster.hit_box[1]
                height = monster.hit_box[2]
                width = monster.hit_box[3]
                if height < player.height:
                    if player.weapon_box[1] <= y <= player.weapon_box[1] + player.weapon_box[3] or player.weapon_box[1] <= y + height <= player.weapon_box[1] +player.weapon_box[3]:
                        if width < player.width:
                            if player.weapon_box[0] <= x <= player.weapon_box[0]+player.weapon_box[2] or player.weapon_box[0] <= x + width <= player.weapon_box[0]+player.weapon_box[2]:
                                        monster.is_injured(text)
                        else:
                            if x <= player.weapon_box[0]<= x + width or x <= player.weapon_box[0] + player.weapon_box[2] <= x + width:
                                monster.is_injured(text)
                else:
                    if y <= player.weapon_box[1] <= y + height or y <= player.weapon_box[1] + player.weapon_box[3] <= y + height:
                        if width < player.width:
                            if player.weapon_box[0] <= x <= player.weapon_box[0]+player.weapon_box[2] or player.weapon_box[0] <= x + width <= player.weapon_box[0]+player.weapon_box[2]:
                                monster.is_injured(text)
                        else:
                            if x <= player.weapon_box[0] <= x + width or x <= player.weapon_box[0] + player.weapon_box[2] <= x + width:
                                monster.is_injured(text)
                if monster.hp<=0:
                    currect_map.ground[monster.random_number][3] += 1
                    monster.alive = False


    if time.time() > player.time:
        if not keys[pygame.K_LCTRL] and not keys[pygame.K_RCTRL]:
            if player.hit_left or player.hit_right:
                if player.hit_left:
                    player.alert_left = True
                    player.left_stand = False
                elif player.hit_right:
                    player.alert_right = True
                    player.right_stand = False
                player.time_alert = time.time() + 3
                player.walkCount = 0
                player.hit_left=player.hit_right=False
            for monster in currect_map.all_monster_dict.keys():
                currect_map.all_monster_dict[monster].injured = False

            if time.time() > player.time_alert:
                if player.alert_left:
                    player.alert_left = False
                    player.right_walk = player.right_stand = False
                    player.left_stand = True

                elif player.alert_right:
                    player.alert_right = False
                    player.left_walk = player.left_stand = False
                    player.right_stand = True





    redrawGameWindow()

pygame.quit()