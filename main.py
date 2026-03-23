import pygame as pg
import math
from random import randint

# SETUP
RESOLUTION = (900,900)
pg.init()
pg.font.init()
screen = pg.display.set_mode(RESOLUTION)
clock = pg.time.Clock()
font = pg.font.Font('BoldPixels.otf',20)
font_blocks = pg.font.Font('BoldPixels.otf', 70)
car_sprite = pg.image.load("car.png").convert_alpha()
enemy_sprite1 = pg.image.load('enemy.png').convert_alpha()
safe_sprite1 = pg.image.load('safe.png')

music = {
    'music1': pg.mixer.Sound('music1.wav'),
    'music2': pg.mixer.Sound('music2.wav'),
    'music3': pg.mixer.Sound('music3.wav'),
    'music4': pg.mixer.Sound('music4.wav'),
}
actual_music = None
car_mask = pg.mask.from_surface(car_sprite)
text_block_color = pg.Vector3(82, 219, 36)

# Escalas
K = round(math.sqrt((RESOLUTION[0]*RESOLUTION[1])/ (900 * 900)),2)
car_sprite.get_size()

car_sprite = pg.transform.scale(car_sprite,(car_sprite.get_size()[0]*K,car_sprite.get_size()[1]*K))
enemy1_sprite = pg.transform.scale(enemy_sprite1,(enemy_sprite1.get_size()[0]*K,enemy_sprite1.get_size()[1]*K))
safe1_sprite = pg.transform.scale(safe_sprite1,(safe_sprite1.get_size()[0]*K,safe_sprite1.get_size()[1]*K))

K_font = round(50*K)
K_font_blocks = round(70*K)

# fonts
font = pg.font.Font('BoldPixels.otf',K_font)
font_blocks = pg.font.Font('BoldPixels.otf', K_font_blocks)

running = True
moving = 0
controlling = 0
time = 0
nextobject_time = 2
minobject_time , maxobject_time = 100, 100
dt = 0

player = {
    "pos" : pg.Vector2(screen.get_width() / 2, screen.get_height() / 2),
    "angle" : 0,
    "velocity": 0,
    "acceleration": 0,
    "angle_acceleration": 180,
    "max_velocity": 300 * K,
    "acceleration_power": 300 / K,
}

SAFE_POSSIBILITY = 10
objects_map = {
    'enemys':{
        'enemy_1'
    },
    'safes':{
        'safe_1'
    }
}

object_dictionary = {
    'enemy_1': {
        'possibility': 10,
        'surface': enemy1_sprite
    },
    'safe_1': {
        'possibility': 10,
        'chance' : {'min':10, 'max':20},
        'surface': safe1_sprite
    }
}

objects_array = []
player_rect = car_sprite.get_rect(center=player['pos'])

class Object():
    
    def __init__(self, position:list, type:str):

        self.type = type
        self.position = position
        self.rect:pg.Rect = object_dictionary[type]['surface'].get_rect(center=self.position)
        self.surface:pg.Surface = object_dictionary[type]['surface']
        self.mask:pg.Mask = pg.mask.from_surface(self.surface)

    def blit(self,window:pg.Surface):
        window.blit(self.surface,self.rect.topleft)
    
    def check_colision(self,target_mask:pg.Mask,target_rect:pg.Rect):
        offset = (self.rect.left - target_rect.left, self.rect.top - target_rect.top)
        if target_mask.overlap(self.mask,offset):
            return True
        
objeto_novo = object()

class Safe_Object(Object):

    def __init__(self, position:list, type:str):
        super().__init__(position, type)
        self.chance = object_dictionary[self.type]['chance']

    def kill_enemies(self):

        rand_min = round(len(objects_array) * 0.1)
        rand_max = round(len(objects_array) * 0.3)
        
        quant = randint(rand_min,rand_max)

        objects_for_kill = []
        objects_array.remove(self)

        for i in range(quant):
            objects_for_kill.append(objects_array[i])

        for object_for_kill in objects_for_kill:
            objects_array.remove(object_for_kill)
            del object_for_kill

        del self
    
def object_contruct(distance:float, type:str = None):
    
    if not(type):
        x = player_rect.x+distance*math.cos(math.radians(player['angle']+176.5))
        y = player_rect.y+distance*math.sin(math.radians(player['angle']+176.5))
        if randint(0,100)/100 <= SAFE_POSSIBILITY/100:
            for safe_object in objects_map['safes']:
                if randint(0,100) <= object_dictionary[safe_object]['possibility']:
                    type = safe_object

            if not(type):
                type = 'safe_1'

            objects_array.append(Safe_Object((x,y),type))
            
        else:
            for enemy_object in objects_map['enemys']:
                if randint(0,100)/100 <= object_dictionary[enemy_object]['possibility']:
                    type = enemy_object

            if not(type):
                type = 'enemy_1'

            objects_array.append(Object((x,y),type))


while running:

    screen.fill("white")
    keys = pg.key.get_pressed()

    # -- Controls -- 
    # ANGLE CHANGES
    
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

    if keys[pg.K_a]:
        controlling = -1
        if moving: 
            player["angle"] -= player["angle_acceleration"] * player["velocity"]/300 * dt

    if keys[pg.K_d]:
        controlling = 1
        if moving: 
            player["angle"] += player["angle_acceleration"] * player["velocity"]/300 * dt

    if player['angle'] > 360:
        player['angle'] = 0
    if player['angle'] < -360:
        player['angle'] = 0

    if keys[pg.K_LSHIFT]:
        player['angle_acceleration'] = 360
    else:
        player['angle_acceleration'] = 180

    # VELOCITY CHANGES
    # increase
    if keys[pg.K_w]:
        moving = 1
        player["acceleration"] = player['acceleration_power']
        player["velocity"] += player["acceleration"]  * dt

    # decrease
    if keys[pg.K_s]:
        moving = -1
        player["acceleration"] = -player['acceleration_power']
        player["velocity"] += player["acceleration"]  * dt


    player["velocity"] = max(-player["max_velocity"],min(player["max_velocity"],player["velocity"]))
    # friction
    if not(keys[pg.K_w]) and not(keys[pg.K_s]) :
        if player["velocity"] != 0:
            player["acceleration"] = 150 * player["velocity"]/abs(player["velocity"])
            player["velocity"] -= player["acceleration"]  * dt

            if player["velocity"] >= -1 and player["velocity"] <= 1:
                moving = 0
                player["velocity"] = 0

    # POSITION GAME
    player['pos'].y -= player["velocity"] * math.sin(math.radians(player['angle'])) * dt
    player['pos'].x -= player["velocity"] * math.cos(math.radians(player['angle'])) * dt

    sprite_updated = pg.transform.rotate(car_sprite,(-player['angle']+90)).convert_alpha()
    player_rect = sprite_updated.get_rect(center=player['pos'])
    player_mask = pg.mask.from_surface(sprite_updated)
    screen.blit(sprite_updated, player_rect)

    # OBJECTS
    if time > nextobject_time:
        time = 0
        nextobject_time = randint(minobject_time , maxobject_time)/100

        object_contruct(randint(round(150*K),round(200*K)))
        

    for object_for_draw in objects_array:
        object_for_draw:Object = object_for_draw
        object_for_draw.blit(screen)
    
    # COLLISION

    for object_check_colision in objects_array:
        object_check_colision:Object = object_check_colision
        colision = object_check_colision.check_colision(player_mask,player_rect)

        if colision and (object_check_colision.type in objects_map['safes']):
            object_check_colision:Safe_Object = object_check_colision

            object_check_colision.kill_enemies()

        elif colision and (object_check_colision.type in objects_map['enemys']):
            running = False

    #MUSIC
    if not(pg.mixer.get_busy()):
        
        new_music = ''

        if len(objects_array) > 50:
            new_music = music['music4']
            text_block_color = (0, 0, 0)

        elif len(objects_array) > 30:
            new_music = music['music3']
            text_block_color = (219, 36, 88)

        elif len(objects_array) >15:
            new_music = music['music2']
            text_block_color = (36, 82, 219)
        else:
            new_music = music['music1']

        if new_music != actual_music:
            try: 
                actual_music.stop()
            except:
                ...
            new_music.set_volume(0.05)
            new_music.play(loops=-1)      
        

    # UPDATE SCREEN
    time += dt
    font_velocity = pg.font.Font('BoldPixels.otf', round(9*abs(player['velocity'])/player["max_velocity"])+(K_font)) 
    text_velocity_surface = font_velocity.render(f"Velocity: {abs(round(player['velocity']/3,1))} km/h ", False, ((40, 70, 189)))
    text_block_surface = font_blocks.render(f'Blocks: {len(objects_array)}',True,text_block_color)
    screen.blit(text_velocity_surface, (screen.get_width() * .05, screen.get_height() * .9))
    screen.blit(text_block_surface,(screen.get_width() * .025, screen.get_height() * .05))
    pg.display.flip()
    dt = clock.tick(75) / 1000

    # TESTS  

pg.quit()