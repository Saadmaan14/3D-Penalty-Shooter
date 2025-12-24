from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import math


camera_pos = (0,500,500)

fovY = 70
GRID_LENGTH =  600
rand_var = 423
WINDOW_W, WINDOW_H = 1000, 800

FIELD_HALF_W = 420
FIELD_HALF_L = 620
FIELD_Z = 0

GOAL_Y = FIELD_HALF_L - 60
GOAL_WIDTH = 460
GOAL_HEIGHT = 260
GOAL_DEPTH = 120
POST_RADIUS = 10

PENALTY_SPOT_Y = -FIELD_HALF_L + 220
BALL_RADIUS = 18

goalkeeper_x=0
goalkeeper_y= GOAL_Y - 25
goalkeeper_z =0

ball_pos=  [0.0, float(PENALTY_SPOT_Y + 45), float(BALL_RADIUS)]


score =0
attempts =0
saves =0

ball_visible=True
ball_in_flight=False
ball_vel =[0.0, 0.0, 0.0]


ui_message = ""
ui_message_timer = 0


charging_power=False
power_value =0.0
power_dir= 1.0


shot_dir = 0.0
keeper_state = "idle"
keeper_dive_dir= 0.0
keeper_anim =0.0
saved_shot = False

KEEPER_DIVE_SPEED= 0.018
KEEPER_DIVE_X= 140.0
KEEPER_DIVE_Z =35.0
KEEPER_DIVE_ROT= 75.0
KEEPER_CLOCKWISE_SPIN_DEG = 90.0
KEEPER_COLLISION_RADIUS= 70.0


def reset_positions():
    global camera_deg
    global ball_visible, ball_in_flight, ball_pos, ball_vel
    global charging_power, power_value, power_dir, shot_dir
    global goalkeeper_x, goalkeeper_y, goalkeeper_z
    global keeper_state, keeper_dive_dir, keeper_anim, saved_shot

    camera_deg = 0.0


    ball_visible = True
    ball_in_flight = False
    ball_pos[0]= float(SHOOTER_X)
    ball_pos[1]= float(SHOOTER_Y + READY_BALL)
    ball_pos[2]= float(BALL_RADIUS)
    ball_vel[0]= 0.0
    ball_vel[1]= 0.0
    ball_vel[2]= 0.0


    charging_power= False
    power_value= 0.0
    power_dir= 1.0
    shot_dir= 0.0


    goalkeeper_x= 0
    goalkeeper_y = GOAL_Y - 25
    goalkeeper_z= 0
    keeper_state = "idle"
    keeper_dive_dir= 0.0
    keeper_anim = 0.0
    saved_shot =False

POWER_SPEED =0.01
GRAVITY =0.5

FORWARD_BASE =10.0
FORWARD_SCALE= 22.0
SIDE_SCALE = 12.0
UP_BASE =10.0
UP_SCALE = 22.0

READY_BALL =110


SHOOTER_X = 0
SHOOTER_Y =PENALTY_SPOT_Y + 200
SHOOTER_Z = 0


camera_deg =0.0
camera_step= 4.0
camera_max =55.0

CAMERA_DIST =220
CAMERA_HEIGHT= 220
LOOK_AHEAD=520


def draw_text(x, y, text, font=None):
    if font is None:
        font = globals().get("GLUT_BITMAP_HELVETICA_18") 
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_shapes():
    glPushMatrix()
    glColor3f(1,0,0)
    glTranslatef(0, 0, 0)  
    glutSolidCube(60)
    glTranslatef(0, 0, 100) 
    glColor3f(0, 1, 0)
    glutSolidCube(60) 

    glColor3f(1, 1, 0)
    glScalef(2, 2, 2)
    gluCylinder(gluNewQuadric(), 40, 5, 150, 10, 10)
    glTranslatef(100, 0, 100) 
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 40, 5, 150, 10, 10)

    glColor3f(0, 1, 1)
    glTranslatef(300, 0, 100) 
    gluSphere(gluNewQuadric(), 80, 10, 10)

    glPopMatrix()


def draw_cylinder(radius, height, slices=16, stacks=4):
    quad = gluNewQuadric()
    gluCylinder(quad, radius, radius, height, slices, stacks)


def draw_sphere(radius, slices=16, stacks=16):
    quad = gluNewQuadric()
    gluSphere(quad, radius, slices, stacks)


def draw_field():

    glBegin(GL_QUADS)
    glColor3f(0.15, 0.45, 0.18)
    glVertex3f(-FIELD_HALF_W, -FIELD_HALF_L, FIELD_Z)
    glVertex3f(FIELD_HALF_W, -FIELD_HALF_L, FIELD_Z)
    glVertex3f(FIELD_HALF_W, FIELD_HALF_L, FIELD_Z)
    glVertex3f(-FIELD_HALF_W, FIELD_HALF_L, FIELD_Z)
    glEnd()


    glColor3f(1, 1, 1)
    glBegin(GL_LINES)

    glVertex3f(-FIELD_HALF_W, 0, FIELD_Z + 0.5)
    glVertex3f(FIELD_HALF_W, 0, FIELD_Z + 0.5)

    glVertex3f(-10, PENALTY_SPOT_Y, FIELD_Z + 0.5)
    glVertex3f(10, PENALTY_SPOT_Y, FIELD_Z + 0.5)
    glVertex3f(0, PENALTY_SPOT_Y - 10, FIELD_Z + 0.5)
    glVertex3f(0, PENALTY_SPOT_Y + 10, FIELD_Z + 0.5)
    glEnd()


    box_w = 420
    box_l = 220
    y0 = GOAL_Y - box_l
    y1 = GOAL_Y
    x0 = -box_w / 2
    x1 = box_w / 2

    glBegin(GL_LINES)
    glVertex3f(x0, y0, FIELD_Z + 0.5); glVertex3f(x1, y0, FIELD_Z + 0.5)
    glVertex3f(x1, y0, FIELD_Z + 0.5); glVertex3f(x1, y1, FIELD_Z + 0.5)
    glVertex3f(x1, y1, FIELD_Z + 0.5); glVertex3f(x0, y1, FIELD_Z + 0.5)
    glVertex3f(x0, y1, FIELD_Z + 0.5); glVertex3f(x0, y0, FIELD_Z + 0.5)
    glEnd()


def draw_stadium():
    def crowd_color(seed: float):

        r = 0.25 + 0.70 * abs(math.sin(seed * 12.9898))
        g = 0.25 + 0.70 * abs(math.sin(seed * 78.233))
        b = 0.25 + 0.70 * abs(math.sin(seed * 39.425))
        return (r, g, b)

    inner_ring = 130
    outer_ring = 360


    glBegin(GL_QUADS)
    glColor3f(0.40, 0.40, 0.43)
    glVertex3f(-FIELD_HALF_W - outer_ring, -FIELD_HALF_L - outer_ring, FIELD_Z - 1.0)
    glVertex3f( FIELD_HALF_W + outer_ring, -FIELD_HALF_L - outer_ring, FIELD_Z - 1.0)
    glVertex3f( FIELD_HALF_W + outer_ring,  FIELD_HALF_L + outer_ring, FIELD_Z - 1.0)
    glVertex3f(-FIELD_HALF_W - outer_ring,  FIELD_HALF_L + outer_ring, FIELD_Z - 1.0)
    glEnd()


    glBegin(GL_QUADS)
    glColor3f(0.08, 0.25, 0.10)
    glVertex3f(-FIELD_HALF_W - inner_ring, -FIELD_HALF_L - inner_ring, FIELD_Z - 0.6)
    glVertex3f( FIELD_HALF_W + inner_ring, -FIELD_HALF_L - inner_ring, FIELD_Z - 0.6)
    glVertex3f( FIELD_HALF_W + inner_ring,  FIELD_HALF_L + inner_ring, FIELD_Z - 0.6)
    glVertex3f(-FIELD_HALF_W - inner_ring,  FIELD_HALF_L + inner_ring, FIELD_Z - 0.6)
    glEnd()


    stand_rows = 4
    step_depth = 70
    step_h = 26
    stand_z = 10
    stand_y0 = FIELD_HALF_L + inner_ring + 35
    stand_y1 = -FIELD_HALF_L - inner_ring - 35
    stand_x0 = FIELD_HALF_W + inner_ring + 35
    stand_x1 = -FIELD_HALF_W - inner_ring - 35

    stand_outer_x = FIELD_HALF_W + inner_ring + 35 + stand_rows * step_depth
    stand_outer_y = FIELD_HALF_L + inner_ring + 35 + stand_rows * step_depth

    wall_h = 240
    wall_th = 34
    stands_depth = stand_rows * step_depth + (step_depth / 2)
    wall_out = inner_ring + 150 + stands_depth + 60

    glColor3f(0.35, 0.35, 0.38)


    glPushMatrix()
    glTranslatef(0, FIELD_HALF_L + wall_out + wall_th / 2, wall_h / 2)
    glScalef(FIELD_HALF_W * 2 + (wall_out + wall_th) * 2, wall_th, wall_h)
    glutSolidCube(1)
    glPopMatrix()


    glPushMatrix()
    glTranslatef(0, -FIELD_HALF_L - wall_out - wall_th / 2, wall_h / 2)
    glScalef(FIELD_HALF_W * 2 + (wall_out + wall_th) * 2, wall_th, wall_h)
    glutSolidCube(1)
    glPopMatrix()


    glPushMatrix()
    glTranslatef(-FIELD_HALF_W - wall_out - wall_th / 2, 0, wall_h / 2)
    glScalef(wall_th, FIELD_HALF_L * 2 + (wall_out + wall_th) * 2, wall_h)
    glutSolidCube(1)
    glPopMatrix()


    glPushMatrix()
    glTranslatef(FIELD_HALF_W + wall_out + wall_th / 2, 0, wall_h / 2)
    glScalef(wall_th, FIELD_HALF_L * 2 + (wall_out + wall_th) * 2, wall_h)
    glutSolidCube(1)
    glPopMatrix()


    for row in range(stand_rows):
        zc = stand_z + row * step_h + (step_h / 2)
        depth_center = row * step_depth + (step_depth / 2)
        w = stand_outer_x * 2

        glColor3f(0.32, 0.32, 0.35)

        glPushMatrix()
        glTranslatef(0, stand_y0 + depth_center, zc)
        glScalef(w, step_depth, step_h)
        glutSolidCube(1)
        glPopMatrix()


        glPushMatrix()
        glTranslatef(0, stand_y1 - depth_center, zc)
        glScalef(w, step_depth, step_h)
        glutSolidCube(1)
        glPopMatrix()


    for row in range(stand_rows):
        zc = stand_z + row * step_h + (step_h / 2)
        depth_center = row * step_depth + (step_depth / 2)
        l = stand_outer_y * 2

        glColor3f(0.32, 0.32, 0.35)

        glPushMatrix()
        glTranslatef(stand_x0 + depth_center, 0, zc)
        glScalef(step_depth, l, step_h)
        glutSolidCube(1)
        glPopMatrix()


        glPushMatrix()
        glTranslatef(stand_x1 - depth_center, 0, zc)
        glScalef(step_depth, l, step_h)
        glutSolidCube(1)
        glPopMatrix()


    seat_dx = 60
    seat_dy = 80
    body = 18

    def draw_person(px, py, pz, seed):

        if abs(math.sin(seed * 0.73)) < 0.18:
            return
        r, g, b = crowd_color(seed)
        glColor3f(r, g, b)
        glPushMatrix()
        glTranslatef(px, py, pz)


        glPushMatrix()
        glScalef(body, body, body)
        glutSolidCube(1)
        glPopMatrix()


        glPushMatrix()
        glTranslatef(0, 0, body * 0.85)
        draw_sphere(body * 0.45, 10, 10)
        glPopMatrix()
        glPopMatrix()


    upper_start = max(0, stand_rows - 2)
    for row in range(upper_start, stand_rows):

        tier_z = stand_z + (row + 1) * step_h
        pz = tier_z + (body / 2)
        depth_center = row * step_depth + (step_depth / 2)

        y_back = stand_y0 + depth_center - (step_depth * 0.35)
        y_front = stand_y1 - depth_center + (step_depth * 0.35)

        x_start = int(math.floor((-FIELD_HALF_W - inner_ring - 100) / seat_dx))
        x_end = int(math.ceil((FIELD_HALF_W + inner_ring + 100) / seat_dx))
        for ix in range(x_start, x_end + 1):
            x = ix * seat_dx
            draw_person(x, y_back, pz, seed=(row * 1000 + ix * 13 + 1.3))
            draw_person(x, y_front, pz, seed=(row * 1000 + ix * 17 + 2.7))


    for row in range(upper_start, stand_rows):
        tier_z = stand_z + (row + 1) * step_h
        pz = tier_z + (body / 2)
        depth_center = row * step_depth + (step_depth / 2)
        x_right = stand_x0 + depth_center - (step_depth * 0.35)
        x_left = stand_x1 - depth_center + (step_depth * 0.35)

        y_start = int(math.floor((-FIELD_HALF_L - inner_ring - 140) / seat_dy))
        y_end = int(math.ceil((FIELD_HALF_L + inner_ring + 140) / seat_dy))
        for iy in range(y_start, y_end + 1):
            y = iy * seat_dy
            draw_person(x_right, y, pz, seed=(row * 2000 + iy * 11 + 3.1))
            draw_person(x_left, y, pz, seed=(row * 2000 + iy * 19 + 4.9))


    tower_h = 560
    tower_r = 18
    tower_y = GOAL_Y + GOAL_DEPTH + 240
    tower_x = (GOAL_WIDTH / 2) + 220

    for sx in (-1, 1):
        glPushMatrix()
        glTranslatef(sx * tower_x, tower_y, FIELD_Z)


        glColor3f(0.55, 0.55, 0.60)
        glPushMatrix()
        draw_cylinder(tower_r, tower_h, slices=18, stacks=6)
        glPopMatrix()


        glColor3f(0.95, 0.95, 0.80)
        glPushMatrix()
        glTranslatef(0, 0, tower_h + 40)
        glScalef(140, 40, 60)
        glutSolidCube(1)
        glPopMatrix()

        glPopMatrix()


def draw_goal():

    glColor3f(1, 1, 1)
    half_w = GOAL_WIDTH / 2
    net_z = 1.0


    glBegin(GL_QUADS)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, 0 + net_z)
    glVertex3f( half_w, GOAL_Y + GOAL_DEPTH, 0 + net_z)
    glVertex3f( half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glEnd()


    glBegin(GL_QUADS)
    glVertex3f(-half_w, GOAL_Y, 0)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, 0)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(-half_w, GOAL_Y, GOAL_HEIGHT)
    glEnd()


    glBegin(GL_QUADS)
    glVertex3f(half_w, GOAL_Y, 0)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, 0)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(half_w, GOAL_Y, GOAL_HEIGHT)
    glEnd()



    def draw_goalpost(radius, height, slices=16, stacks=6):
        quad = gluNewQuadric()
        gluCylinder(quad, radius, radius, height, slices, stacks)


    glPushMatrix()
    glTranslatef(-half_w, GOAL_Y, FIELD_Z)
    glColor3f(0.85, 0.9, 1.0)
    draw_goalpost(POST_RADIUS, GOAL_HEIGHT)
    glPopMatrix()


    glPushMatrix()
    glTranslatef(half_w, GOAL_Y, FIELD_Z)
    glColor3f(0.85, 0.9, 1.0)
    draw_goalpost(POST_RADIUS, GOAL_HEIGHT)
    glPopMatrix()


    glPushMatrix()
    glTranslatef(-half_w, GOAL_Y, GOAL_HEIGHT)
    glRotatef(90, 0, 1, 0)
    glColor3f(0.85, 0.9, 1.0)
    draw_goalpost(POST_RADIUS, GOAL_WIDTH)
    glPopMatrix()



    net_depth = GOAL_DEPTH
    net_step = 25

    glColor3f(0.9, 0.9, 0.9)


    glBegin(GL_QUADS)
    glVertex3f(-half_w, GOAL_Y + net_depth, 0)
    glVertex3f( half_w, GOAL_Y + net_depth, 0)
    glVertex3f( half_w, GOAL_Y + net_depth, GOAL_HEIGHT)
    glVertex3f(-half_w, GOAL_Y + net_depth, GOAL_HEIGHT)
    glEnd()


    for side in (-1, 1):
        glBegin(GL_QUADS)
        glVertex3f(side * half_w, GOAL_Y, 0)
        glVertex3f(side * half_w, GOAL_Y + net_depth, 0)
        glVertex3f(side * half_w, GOAL_Y + net_depth, GOAL_HEIGHT)
        glVertex3f(side * half_w, GOAL_Y, GOAL_HEIGHT)
        glEnd()


    glColor3f(0.85, 0.85, 0.9)
    glBegin(GL_LINES)

    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, FIELD_Z)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, FIELD_Z)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, FIELD_Z)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, FIELD_Z)

    glVertex3f(-half_w, GOAL_Y, FIELD_Z)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, FIELD_Z)
    glVertex3f(half_w, GOAL_Y, FIELD_Z)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, FIELD_Z)
    glVertex3f(-half_w, GOAL_Y, GOAL_HEIGHT)
    glVertex3f(-half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glVertex3f(half_w, GOAL_Y, GOAL_HEIGHT)
    glVertex3f(half_w, GOAL_Y + GOAL_DEPTH, GOAL_HEIGHT)
    glEnd()


def draw_goalkeeper():
    glPushMatrix()

    t = max(0.0, min(1.0, keeper_anim))
    ease = t * t * (3.0 - 2.0 * t)


    dive_x = keeper_dive_dir * (KEEPER_DIVE_X * ease)
    dive_z = -KEEPER_DIVE_Z * ease


    tilt_y = keeper_dive_dir * (KEEPER_DIVE_ROT * ease)


    glTranslatef(goalkeeper_x + dive_x, goalkeeper_y, goalkeeper_z)


    glTranslatef(0, 0, 25)
    glRotatef(tilt_y, 0, 1, 0)
    glTranslatef(0, 0, -25)


    tilt_rad = math.radians(abs(tilt_y))
    max_x_low = 25.0
    pivot_z = 25.0
    ground_lift = max(0.0, max_x_low * math.sin(tilt_rad) + pivot_z * math.cos(tilt_rad) - pivot_z)
    z_offset = dive_z + ground_lift
    if z_offset < 0.0:
        z_offset = 0.0
    glTranslatef(0, 0, z_offset)




    arm_t = 0.0
    if keeper_state == "diving":
        arm_t = max(0.0, min(1.0, keeper_anim))
    elif keeper_state == "fallen":
        arm_t = 1.0


    ARM_UP_ALL = 22 * arm_t
    ARM_REACH_UP_DEG = 70 * arm_t


    BODY_HALF_X = 55.0 / 2.0
    BODY_CENTER_Z = 55.0
    BODY_HALF_Z = 70.0 / 2.0

    ARM_THICK_Y = 18.0
    ARM_THICK_Z = 25.0
    ARM_LEN = 55.0
    HAND_R = 10.0

    def draw_keeper_arm(sx):
        glPushMatrix()


        x = sx * BODY_HALF_X
        z = (BODY_CENTER_Z + (BODY_HALF_Z * 0.25)) + ARM_UP_ALL

        glTranslatef(x, 0, z)


        if arm_t > 0.0 and sx == keeper_dive_dir:
            glRotatef(-sx * ARM_REACH_UP_DEG, 0, 1, 0)

        glColor3f(0.2, 0.35, 0.9)


        glPushMatrix()
        glTranslatef(sx * (ARM_LEN / 2.0), 0, 0)
        glScalef(ARM_LEN, ARM_THICK_Y, ARM_THICK_Z)
        glutSolidCube(1)
        glPopMatrix()

        glColor3f(0.9, 0.8, 0.7)
        glPushMatrix()
        glTranslatef(sx * (ARM_LEN + HAND_R), 0, 0)
        draw_sphere(HAND_R, 12, 12)
        glPopMatrix()

        glPopMatrix()


    glColor3f(0.1, 0.1, 0.15)
    for sx in (-1, 1):
        glPushMatrix()
        glTranslatef(sx * 16, 0, 20)
        glScalef(18, 20, 40)
        glutSolidCube(1)
        glPopMatrix()




    if keeper_dive_dir in (-1, 1, -1.0, 1.0):
        trailing = -1 if keeper_dive_dir > 0 else 1
        leading = 1 if keeper_dive_dir > 0 else -1
        draw_keeper_arm(trailing)
    else:

        draw_keeper_arm(-1)
        draw_keeper_arm(1)

    glColor3f(0.2, 0.35, 0.9)
    glPushMatrix()
    glTranslatef(0, 0, 55)
    glScalef(55, 25, 70)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(0.9, 0.8, 0.7)
    glPushMatrix()
    glTranslatef(0, 0, 110)
    draw_sphere(18, 16, 16)
    glPopMatrix()

    if keeper_dive_dir in (-1, 1, -1.0, 1.0):
        leading = 1 if keeper_dive_dir > 0 else -1
        draw_keeper_arm(leading)

    glPopMatrix()






def draw_shooter():

    glPushMatrix()
    glTranslatef(SHOOTER_X, SHOOTER_Y, SHOOTER_Z)
    glRotatef(180, 0, 0, 1)

    glColor3f(0.1, 0.1, 0.12)
    for sx in (-1, 1):
        glPushMatrix()
        glTranslatef(sx * 14, 0, 30)
        glScalef(18, 20, 60)
        glutSolidCube(1)
        glPopMatrix()


    glColor3f(0.9, 0.15, 0.15)
    glPushMatrix()

    glTranslatef(0, 0, 82)
    glScalef(45, 25, 40)
    glutSolidCube(1)
    glPopMatrix()

    glColor3f(0.92, 0.82, 0.72)
    glPushMatrix()
    glTranslatef(0, 0, 120)
    draw_sphere(16, 16, 16)
    glPopMatrix()

    glColor3f(1.0, 0.0, 0.0)
    for sx in (-1, 1):
        glPushMatrix()
        glTranslatef(sx * 34, 0, 92)
        glScalef(14, 14, 34)
        glutSolidCube(1)
        glPopMatrix()

        glPushMatrix()
        glTranslatef(sx * 34, 0, 74)
        draw_sphere(9, 12, 12)
        glPopMatrix()

    glPopMatrix()


def draw_ball():
    global ball_pos
    if not ball_visible:
        return

    if not ball_in_flight:
        ball_pos[0] = SHOOTER_X
        ball_pos[1] = SHOOTER_Y + READY_BALL
        ball_pos[2] = BALL_RADIUS

    glColor3f(1.0, 0.92, 0.15)
    glPushMatrix()
    glTranslatef(ball_pos[0], ball_pos[1], ball_pos[2])
    draw_sphere(BALL_RADIUS, 18, 18)
    glPopMatrix()


def draw_power_bar(x=10, y=710, w=260, h=18):

    fill_w = int(w * max(0.0, min(1.0, power_value)))

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()


    glColor3f(1, 1, 1)

    glBegin(GL_LINES)
    glVertex3f(x, y, 0.0); glVertex3f(x + w, y, 0.0)
    glVertex3f(x + w, y, 0.0); glVertex3f(x + w, y + h, 0.0)
    glVertex3f(x + w, y + h, 0.0); glVertex3f(x, y + h, 0.0)
    glVertex3f(x, y + h, 0.0); glVertex3f(x, y, 0.0)
    glEnd()


    if charging_power:
        if power_value < 0.3:
            glColor3f(0.2, 0.9, 0.2)
        elif power_value < 0.8:
            glColor3f(0.9, 0.2, 0.2)
        else:
            glColor3f(0.9, 0.8, 0.1)
    else:
        glColor3f(0.4, 0.4, 0.4)

    glBegin(GL_QUADS)
    glVertex3f(x + 1, y + 1, 0.0)
    glVertex3f(x + 1 + fill_w, y + 1, 0.0)
    glVertex3f(x + 1 + fill_w, y + h - 1, 0.0)
    glVertex3f(x + 1, y + h - 1, 0.0)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def keyboardListener(key, x, y):
    global camera_deg


    if key == b' ':
        reset_positions()
        return

    if key == b'a':
        camera_deg = max(-camera_max, camera_deg - camera_step)
        return
    if key == b'd':
        camera_deg = min(camera_max, camera_deg + camera_step)
        return



def specialKeyListener(key, x, y):

    global charging_power, power_value, power_dir, shot_dir
    global ball_in_flight, ball_visible, attempts
    global ball_pos, ball_vel
    global keeper_state, keeper_dive_dir, keeper_anim, saved_shot

    if key != GLUT_KEY_LEFT and key != GLUT_KEY_RIGHT:
        return

    direction = -1.0 if key == GLUT_KEY_LEFT else 1.0



    if (not charging_power) and (not ball_in_flight):
        ball_visible = True
        charging_power = True
        shot_dir = 0.0
        power_value = 0.0
        power_dir = 1.0


        saved_shot = False
        keeper_dive_dir = direction
        keeper_anim = 0.0      
        keeper_state = "primed"

        ball_pos[0] = float(SHOOTER_X)
        ball_pos[1] = float(SHOOTER_Y + READY_BALL)
        ball_pos[2] = float(BALL_RADIUS)
        ball_vel[0] = 0.0
        ball_vel[1] = 0.0
        ball_vel[2] = 0.0

        global ui_message, ui_message_timer
        ui_message = "SHOOT"
        ui_message_timer = 9999

        return



    if charging_power and (not ball_in_flight) and ball_visible:
        shot_dir = direction

        ball_in_flight = True
        charging_power = False
        attempts += 1


        if keeper_dive_dir == 0.0:
            keeper_dive_dir = direction
        keeper_state = "diving"
        keeper_anim = 0.0

        ball_pos[0] = float(SHOOTER_X)
        ball_pos[1] = float(SHOOTER_Y + READY_BALL)
        ball_pos[2] = float(BALL_RADIUS)

        vy = FORWARD_BASE + power_value * FORWARD_SCALE
        vx = direction * (power_value * SIDE_SCALE)
        vz = UP_BASE + power_value * UP_SCALE
        ball_vel[0] = vx
        ball_vel[1] = vy
        ball_vel[2] = vz

        ui_message = ""
        ui_message_timer = 0

        return



def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    global camera_pos

    player_x, player_y, player_z = SHOOTER_X, SHOOTER_Y, SHOOTER_Z
    cam_rot = math.radians(camera_deg)


    forward_x = math.sin(cam_rot)
    forward_y = math.cos(cam_rot)

    cam_x = player_x - forward_x * CAMERA_DIST
    cam_y = player_y - forward_y * CAMERA_DIST
    cam_z = player_z + CAMERA_HEIGHT


    cam_x = max(-FIELD_HALF_W + 40, min(FIELD_HALF_W - 40, cam_x))
    cam_y = max(-FIELD_HALF_L + 40, min(FIELD_HALF_L - 40, cam_y))

    camera_pos = (cam_x, cam_y, cam_z)

    look_x = player_x + forward_x * LOOK_AHEAD
    look_y = player_y + forward_y * LOOK_AHEAD
    look_z = GOAL_HEIGHT * 0.55

    gluLookAt(cam_x, cam_y, cam_z,
              look_x, look_y, look_z,
              0, 0, 1)


def idle():
    global charging_power, power_value, power_dir
    global ball_in_flight, ball_visible, ball_pos, ball_vel, score, saves
    global keeper_state, keeper_dive_dir, keeper_anim, saved_shot
    global ui_message, ui_message_timer


    if charging_power and (not ball_in_flight):
        power_value += power_dir * POWER_SPEED
        if power_value >= 1.0:
            power_value = 1.0
            power_dir = -1.0
        elif power_value <= 0.0:
            power_value = 0.0
            power_dir = 1.0


    BALL_TIME_SCALE = 0.1


    if keeper_state == "diving":
        keeper_anim += KEEPER_DIVE_SPEED
        if keeper_anim >= 1.0:
            keeper_anim = 1.0
            keeper_state = "fallen"

    if ball_in_flight:

        ball_pos[0] += ball_vel[0] * BALL_TIME_SCALE
        ball_pos[1] += ball_vel[1] * BALL_TIME_SCALE
        ball_pos[2] += ball_vel[2] * BALL_TIME_SCALE


        ball_vel[2] -= GRAVITY * BALL_TIME_SCALE * 2

        t = max(0.0, min(1.0, keeper_anim))
        ease = t * t * (3.0 - 2.0 * t)
        keeper_eff_x = goalkeeper_x + keeper_dive_dir * (KEEPER_DIVE_X * ease)
        keeper_eff_y = goalkeeper_y
        keeper_eff_z = goalkeeper_z + 60 + (-KEEPER_DIVE_Z * ease)

        dx = ball_pos[0] - keeper_eff_x
        dy = ball_pos[1] - keeper_eff_y
        dz = ball_pos[2] - keeper_eff_z
        dist2 = dx * dx + dy * dy + dz * dz

        keeper_rad = KEEPER_COLLISION_RADIUS + 30.0 * ease
        hit = dist2 <= (keeper_rad + BALL_RADIUS) * (keeper_rad + BALL_RADIUS)

        if hit and (not saved_shot):
            saved_shot = True
            saves += 1
            ui_message = "SAVED!"
            ui_message_timer = 600


            ball_pos[1] = goalkeeper_y - 10
            ball_vel[1] = -abs(ball_vel[1]) * 0.65
            ball_vel[0] = -ball_vel[0] * 0.5
            ball_vel[2] = abs(ball_vel[2]) * 0.45 + 3.0


        if ball_pos[2] < BALL_RADIUS:
            ball_pos[2] = BALL_RADIUS
            if ball_vel[2] < -0.5:
                ball_vel[2] *= -0.25
                ball_vel[0] *= 0.96
                ball_vel[1] *= 0.98
            else:
                ball_vel[2] = 0.0


        if ball_pos[1] >= GOAL_Y:
            inside_posts = abs(ball_pos[0]) <= (GOAL_WIDTH / 2 - BALL_RADIUS)
            under_bar = ball_pos[2] <= (GOAL_HEIGHT - BALL_RADIUS)

            if inside_posts and under_bar:
                score += 1
                ui_message = "GOAL!"
                ui_message_timer = 180
            else:

                if not saved_shot:
                    ui_message = "MISS!"
                    ui_message_timer = 180

            ball_visible = False
            ball_in_flight = False

        if abs(ball_pos[0]) > FIELD_HALF_W + 200 or ball_pos[1] > FIELD_HALF_L + 250:
            ball_visible = False
            ball_in_flight = False

        if ui_message_timer > 0:
            ui_message_timer -= 1
            if ui_message_timer == 0:
                ui_message = ""

    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT)
    glClear(GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, WINDOW_W, WINDOW_H)


    setupCamera()

    draw_field()
    draw_stadium()
    draw_goal()
    draw_goalkeeper()
    draw_ball()
    draw_shooter()

    draw_text(10, 770, f"Penalty Shootout 3D")
    draw_text(10, 745, f"Score: {score}   Saves: {saves}   Attempts: {attempts}")
    draw_text(10, 695, f"Power: {int(power_value * 100)}%")
    draw_text(450, 660, ui_message, globals().get("GLUT_BITMAP_HELVETICA_18") or globals().get("GLUT_BITMAP_9_BY_15"))
    draw_power_bar()

    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(int(GLUT_DOUBLE) + int(GLUT_RGB) + int(GLUT_DEPTH))
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"3D Shootout")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()