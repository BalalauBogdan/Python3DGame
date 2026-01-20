import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import random


class Renderer:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.enemyTexture = None
        self.groundTexture = None
        self.buildingTexture = None
        self.torchFlicker = 0

    def initOpenGL(self):
        # Projection
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(70, (self.width / self.height), 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)

        # Depth and lighting
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_LIGHT1)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        # Lights
        glLight(GL_LIGHT0, GL_POSITION, (5, 10, 5, 1))
        glLight(GL_LIGHT0, GL_AMBIENT, (0.5, 0.5, 0.6, 1))
        glLight(GL_LIGHT0, GL_DIFFUSE, (1, 0.95, 0.8, 1))

        glLight(GL_LIGHT1, GL_AMBIENT, (0.3, 0.2, 0.1, 1))
        glLight(GL_LIGHT1, GL_DIFFUSE, (1.0, 0.7, 0.3, 1))
        glLight(GL_LIGHT1, GL_CONSTANT_ATTENUATION, 1.0)
        glLight(GL_LIGHT1, GL_LINEAR_ATTENUATION, 0.09)
        glLight(GL_LIGHT1, GL_QUADRATIC_ATTENUATION, 0.032)

        # Fog
        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_EXP)
        glFogfv(GL_FOG_COLOR, (0.53, 0.8, 0.98, 1))
        glFogf(GL_FOG_DENSITY, 0.01)

        # Load textures
        self.enemyTexture = self.loadTexture("cactus_texture.png")
        self.groundTexture = self.createGroundTexture()
        self.buildingTexture = self.createBuildingTexture()

    def loadTexture(self, filename):
        try:
            import os
            if not os.path.exists(filename):
                return None

            texture_surface = pygame.image.load(filename)
            texture_data = pygame.image.tostring(texture_surface, "RGBA", 1)
            width = texture_surface.get_width()
            height = texture_surface.get_height()

            texture = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, texture_data)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            return texture
        except:
            return None

    def createGroundTexture(self):
        size = 64
        texture_surface = pygame.Surface((size, size))

        for x in range(size):
            for y in range(size):
                base_green = 60 + random.randint(-10, 10)
                green_variation = 80 + random.randint(-20, 20)
                brown = 40 + random.randint(-10, 10)
                texture_surface.set_at((x, y), (brown, base_green + green_variation, brown))

        texture_data = pygame.image.tostring(texture_surface, "RGB", 0)
        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, size, size, 0, GL_RGB, GL_UNSIGNED_BYTE, texture_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        return texture

    def createBuildingTexture(self):
        size = 64
        texture_surface = pygame.Surface((size, size))

        for x in range(size):
            for y in range(size):
                brick_row = (y // 8) % 2
                if (x % 8 == 0) or (y % 8 == 0):
                    color = (100 + random.randint(-5, 5), 100 + random.randint(-5, 5), 100 + random.randint(-5, 5))
                else:
                    base = 140 + random.randint(-20, 20)
                    color = (base, base - 20, base - 40)
                texture_surface.set_at((x, y), color)

        texture_data = pygame.image.tostring(texture_surface, "RGB", 0)
        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, size, size, 0, GL_RGB, GL_UNSIGNED_BYTE, texture_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        return texture

    def updateDynamicLight(self, playerPos, yaw):
        self.torchFlicker += 0.1
        flicker = 0.9 + math.sin(self.torchFlicker * 5) * 0.1

        yawRad = math.radians(yaw)
        lightX = playerPos[0] + math.sin(yawRad) * 0.5
        lightY = playerPos[1] + 1.5
        lightZ = playerPos[2] - math.cos(yawRad) * 0.5

        glLight(GL_LIGHT1, GL_POSITION, (lightX, lightY, lightZ, 1))
        glLight(GL_LIGHT1, GL_DIFFUSE, (1.0 * flicker, 0.7 * flicker, 0.3 * flicker, 1))

    def render3D(self, player, world, enemies, particles):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glClearColor(0.53, 0.8, 0.98, 1)
        glLoadIdentity()

        self.updateDynamicLight(player.pos, player.yaw)

        glRotatef(-player.pitch, 1, 0, 0)
        glRotatef(-player.yaw, 0, 1, 0)
        glTranslatef(-player.pos[0], -player.pos[1], -player.pos[2])

        self.drawGround()
        self.drawSafeHouse(world)

        # Shadows
        for cube in world.cubes:
            self.drawShadow(cube['pos'], cube['size'])
        for enemy in enemies:
            if enemy.alive:
                self.drawShadow(enemy.pos, enemy.size)

        # Objects
        for cube in world.cubes:
            self.drawCube(cube['pos'], cube['size'], cube['color'])
        for enemy in enemies:
            if enemy.alive:
                self.drawEnemy(enemy, player.yaw, player.pitch)

        self.drawParticles(particles, player.yaw, player.pitch)
        self.drawWeapon(player)

        # UI
        self.drawCrosshair()
        self.drawHealthBar(player)
        self.drawDamageFlash(player)
        if world.isPlayerNearDoor(player.pos):
            self.drawDoorPrompt(world.doorOpen)
        if world.isPlayerNearHealthButton(player.pos):
            self.drawHealthButtonPrompt(world.healthButtonCooldown)
        if player.healthButtonMessageTime > 0:
            self.drawHealthButtonMessage(player.healthButtonMessageTime, player.healthButtonMessageDuration)

        pygame.display.flip()

    def drawGround(self):
        if self.groundTexture:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.groundTexture)
            glColor3f(1, 1, 1)
        else:
            glColor3f(0.35, 0.55, 0.25)

        size = 100
        texRepeat = 20

        glBegin(GL_QUADS)
        glNormal3f(0, 1, 0)
        glTexCoord2f(0, 0)
        glVertex3f(-size/2, -1, -size/2)
        glTexCoord2f(texRepeat, 0)
        glVertex3f(size/2, -1, -size/2)
        glTexCoord2f(texRepeat, texRepeat)
        glVertex3f(size/2, -1, size/2)
        glTexCoord2f(0, texRepeat)
        glVertex3f(-size/2, -1, size/2)
        glEnd()

        if self.groundTexture:
            glDisable(GL_TEXTURE_2D)

    def drawCube(self, pos, size, color):
        x, y, z = pos
        w, h, d = size

        glPushMatrix()
        glTranslatef(x, y, z)

        vertices = [
            [-w/2, -h/2, -d/2], [w/2, -h/2, -d/2], [w/2, h/2, -d/2], [-w/2, h/2, -d/2],
            [-w/2, -h/2, d/2], [w/2, -h/2, d/2], [w/2, h/2, d/2], [-w/2, h/2, d/2]
        ]
        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4],
            [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5]
        ]
        texCoords = [[0, 0], [1, 0], [1, 1], [0, 1]]

        if self.buildingTexture:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.buildingTexture)
            glColor3f(*color)
        else:
            glColor3f(*color)

        glBegin(GL_QUADS)
        for face in faces:
            for i, vertex in enumerate(face):
                if self.buildingTexture:
                    glTexCoord2fv(texCoords[i])
                glVertex3fv(vertices[vertex])
        glEnd()

        if self.buildingTexture:
            glDisable(GL_TEXTURE_2D)

        glPopMatrix()

    def drawEnemy(self, enemy, yaw, pitch):
        x, y, z = enemy.pos
        w, h, d = enemy.size

        glPushMatrix()
        glTranslatef(x, y, z)

        vertices = [
            [-w/2, -h/2, -d/2], [w/2, -h/2, -d/2], [w/2, h/2, -d/2], [-w/2, h/2, -d/2],
            [-w/2, -h/2, d/2], [w/2, -h/2, d/2], [w/2, h/2, d/2], [-w/2, h/2, d/2]
        ]
        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4],
            [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5]
        ]
        texCoords = [[0, 0], [1, 0], [1, 1], [0, 1]]

        if self.enemyTexture:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.enemyTexture)
            glColor3f(1, 1, 1)
        else:
            glColor3f(*enemy.color)

        glBegin(GL_QUADS)
        for face in faces:
            for i, vertex in enumerate(face):
                if self.enemyTexture:
                    glTexCoord2fv(texCoords[i])
                glVertex3fv(vertices[vertex])
        glEnd()

        if self.enemyTexture:
            glDisable(GL_TEXTURE_2D)

        glPopMatrix()

        self.drawEnemyHealthBar(enemy, yaw, pitch)

    def drawEnemyHealthBar(self, enemy, yaw, pitch):
        x, y, z = enemy.pos
        h = enemy.size[1]
        healthPercent = enemy.health / enemy.maxHealth

        glDisable(GL_LIGHTING)
        glDisable(GL_DEPTH_TEST)

        glPushMatrix()
        glTranslatef(x, y + h/2 + 0.5, z)
        glRotatef(-yaw, 0, 1, 0)
        glRotatef(pitch, 1, 0, 0)

        barWidth, barHeight = 1.5, 0.15

        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex3f(-barWidth/2, 0, 0)
        glVertex3f(barWidth/2, 0, 0)
        glVertex3f(barWidth/2, barHeight, 0)
        glVertex3f(-barWidth/2, barHeight, 0)
        glEnd()

        healthWidth = barWidth * healthPercent
        if healthPercent > 0.6:
            glColor3f(0, 1, 0)
        elif healthPercent > 0.3:
            glColor3f(1, 1, 0)
        else:
            glColor3f(1, 0, 0)

        glBegin(GL_QUADS)
        glVertex3f(-barWidth/2, 0, 0)
        glVertex3f(-barWidth/2 + healthWidth, 0, 0)
        glVertex3f(-barWidth/2 + healthWidth, barHeight, 0)
        glVertex3f(-barWidth/2, barHeight, 0)
        glEnd()

        glPopMatrix()
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

    def drawShadow(self, pos, size):
        x, z = pos[0], pos[2]
        shadowSize = max(size[0], size[2]) * 0.8

        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)

        glColor4f(0, 0, 0, 0.3)
        glBegin(GL_QUADS)
        glVertex3f(x - shadowSize/2, -0.99, z - shadowSize/2)
        glVertex3f(x + shadowSize/2, -0.99, z - shadowSize/2)
        glVertex3f(x + shadowSize/2, -0.99, z + shadowSize/2)
        glVertex3f(x - shadowSize/2, -0.99, z + shadowSize/2)
        glEnd()

        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)

    def drawSafeHouse(self, world):
        x, y, z = world.safeHousePos
        w, h, d = world.safeHouseSize
        wallColor = [0.6, 0.4, 0.2]

        if self.buildingTexture:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.buildingTexture)
            glColor3f(*wallColor)
        else:
            glColor3f(*wallColor)

        # Walls
        glBegin(GL_QUADS)
        # Back
        glTexCoord2f(0, 0); glVertex3f(x - w/2, y, z - d/2)
        glTexCoord2f(2, 0); glVertex3f(x + w/2, y, z - d/2)
        glTexCoord2f(2, 1); glVertex3f(x + w/2, y + h, z - d/2)
        glTexCoord2f(0, 1); glVertex3f(x - w/2, y + h, z - d/2)
        # Left
        glTexCoord2f(0, 0); glVertex3f(x - w/2, y, z - d/2)
        glTexCoord2f(2, 0); glVertex3f(x - w/2, y, z + d/2)
        glTexCoord2f(2, 1); glVertex3f(x - w/2, y + h, z + d/2)
        glTexCoord2f(0, 1); glVertex3f(x - w/2, y + h, z - d/2)
        # Right
        glTexCoord2f(0, 0); glVertex3f(x + w/2, y, z - d/2)
        glTexCoord2f(2, 0); glVertex3f(x + w/2, y, z + d/2)
        glTexCoord2f(2, 1); glVertex3f(x + w/2, y + h, z + d/2)
        glTexCoord2f(0, 1); glVertex3f(x + w/2, y + h, z - d/2)
        glEnd()

        if self.buildingTexture:
            glDisable(GL_TEXTURE_2D)

        # Roof and floor
        glColor3f(0.5, 0.3, 0.1)
        glBegin(GL_QUADS)
        glVertex3f(x - w/2, y + h, z - d/2)
        glVertex3f(x + w/2, y + h, z - d/2)
        glVertex3f(x + w/2, y + h, z + d/2)
        glVertex3f(x - w/2, y + h, z + d/2)
        glEnd()

        glColor3f(0.4, 0.3, 0.15)
        glBegin(GL_QUADS)
        glVertex3f(x - w/2, y, z - d/2)
        glVertex3f(x + w/2, y, z - d/2)
        glVertex3f(x + w/2, y, z + d/2)
        glVertex3f(x - w/2, y, z + d/2)
        glEnd()

        # Front wall with door
        doorWidth, doorHeight = 1.5, 3
        glColor3f(*wallColor)

        glBegin(GL_QUADS)
        # Left part
        glVertex3f(x - w/2, y, z + d/2)
        glVertex3f(x - doorWidth/2, y, z + d/2)
        glVertex3f(x - doorWidth/2, y + h, z + d/2)
        glVertex3f(x - w/2, y + h, z + d/2)
        # Right part
        glVertex3f(x + doorWidth/2, y, z + d/2)
        glVertex3f(x + w/2, y, z + d/2)
        glVertex3f(x + w/2, y + h, z + d/2)
        glVertex3f(x + doorWidth/2, y + h, z + d/2)
        # Top part
        glVertex3f(x - doorWidth/2, y + doorHeight, z + d/2)
        glVertex3f(x + doorWidth/2, y + doorHeight, z + d/2)
        glVertex3f(x + doorWidth/2, y + h, z + d/2)
        glVertex3f(x - doorWidth/2, y + h, z + d/2)
        glEnd()

        # Door (if closed)
        if not world.doorOpen:
            glColor3f(0.3, 0.2, 0.1)
            glBegin(GL_QUADS)
            glVertex3f(x - doorWidth/2, y, z + d/2 + 0.01)
            glVertex3f(x + doorWidth/2, y, z + d/2 + 0.01)
            glVertex3f(x + doorWidth/2, y + doorHeight, z + d/2 + 0.01)
            glVertex3f(x - doorWidth/2, y + doorHeight, z + d/2 + 0.01)
            glEnd()

        # Health button
        buttonSize = 0.6
        buttonX, buttonY, buttonZ = x, y + 2.5, z - d/2

        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex3f(buttonX - buttonSize/2, buttonY - buttonSize/2, buttonZ + 0.01)
        glVertex3f(buttonX + buttonSize/2, buttonY - buttonSize/2, buttonZ + 0.01)
        glVertex3f(buttonX + buttonSize/2, buttonY + buttonSize/2, buttonZ + 0.01)
        glVertex3f(buttonX - buttonSize/2, buttonY + buttonSize/2, buttonZ + 0.01)
        glEnd()

        if world.healthButtonCooldown > 0:
            glColor3f(0.5, 0.1, 0.1)
        else:
            glColor3f(0.1, 0.8, 0.1)

        glPushMatrix()
        glTranslatef(buttonX, buttonY, buttonZ + 0.05)
        glScalef(buttonSize * 0.6, buttonSize * 0.6, 0.15)
        self.drawSimpleCube()
        glPopMatrix()

        # Medical cross
        glColor3f(1, 1, 1)
        glLineWidth(3)
        glBegin(GL_LINES)
        glVertex3f(buttonX - 0.15, buttonY, buttonZ + 0.08)
        glVertex3f(buttonX + 0.15, buttonY, buttonZ + 0.08)
        glVertex3f(buttonX, buttonY - 0.15, buttonZ + 0.08)
        glVertex3f(buttonX, buttonY + 0.15, buttonZ + 0.08)
        glEnd()
        glLineWidth(1)

    def drawSimpleCube(self):
        vertices = [
            [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],
            [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]
        ]
        faces = [
            [0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4],
            [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5]
        ]
        glBegin(GL_QUADS)
        for face in faces:
            for vertex in face:
                glVertex3fv(vertices[vertex])
        glEnd()

    def drawParticles(self, particles, yaw, pitch):
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)

        for particle in particles:
            alpha = particle.getAlpha()

            glPushMatrix()
            glTranslatef(*particle.pos)
            glRotatef(-yaw, 0, 1, 0)
            glRotatef(pitch, 1, 0, 0)

            size = particle.size
            glColor4f(*particle.color, alpha)

            glBegin(GL_QUADS)
            glVertex3f(-size, -size, 0)
            glVertex3f(size, -size, 0)
            glVertex3f(size, size, 0)
            glVertex3f(-size, size, 0)
            glEnd()

            glPopMatrix()

        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)

    def drawWeapon(self, player):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluPerspective(70, (self.width / self.height), 0.01, 10.0)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        weaponX = 0.3
        weaponY = -0.2 - player.weaponRecoil * 0.05
        weaponZ = -0.5

        glTranslatef(weaponX, weaponY, weaponZ)
        glRotatef(10, 0, 1, 0)
        glRotatef(-5, 1, 0, 0)

        glDisable(GL_FOG)

        # Barrel
        glColor3f(0.2, 0.2, 0.2)
        glPushMatrix()
        glScalef(0.05, 0.05, 0.2)
        self.drawSimpleCube()
        glPopMatrix()

        # Handle
        glColor3f(0.3, 0.3, 0.3)
        glPushMatrix()
        glTranslatef(0, 0, -0.1)
        glScalef(0.08, 0.08, 0.05)
        self.drawSimpleCube()
        glPopMatrix()

        glEnable(GL_FOG)

        if player.muzzleFlashTime > 0:
            self.drawMuzzleFlash(player.muzzleFlashTime, player.muzzleFlashDuration)

        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def drawMuzzleFlash(self, flashTime, flashDuration):
        alpha = flashTime / flashDuration

        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE)

        glPushMatrix()
        glTranslatef(0, 0, -0.25)

        size = 0.15 * alpha
        glColor4f(1, 0.9, 0.3, alpha)

        glBegin(GL_TRIANGLES)
        for i in range(8):
            angle1 = (i / 8.0) * 2 * math.pi
            angle2 = ((i + 1) / 8.0) * 2 * math.pi
            glVertex3f(0, 0, 0)
            glVertex3f(math.cos(angle1) * size, math.sin(angle1) * size, 0.1)
            glVertex3f(math.cos(angle2) * size, math.sin(angle2) * size, 0.1)
        glEnd()

        glPopMatrix()
        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)

    def drawCrosshair(self):
        self.setup2D()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        glColor3f(0, 1, 0)
        glLineWidth(2)

        cx, cy = self.width // 2, self.height // 2
        size = 10

        glBegin(GL_LINES)
        glVertex2f(cx - size, cy)
        glVertex2f(cx + size, cy)
        glVertex2f(cx, cy - size)
        glVertex2f(cx, cy + size)
        glEnd()

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        self.restore3D()

    def drawHealthBar(self, player):
        self.setup2D()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        barWidth, barHeight = 200, 20
        barX, barY = 20, self.height - 40

        glColor3f(0.2, 0.2, 0.2)
        glBegin(GL_QUADS)
        glVertex2f(barX, barY)
        glVertex2f(barX + barWidth, barY)
        glVertex2f(barX + barWidth, barY + barHeight)
        glVertex2f(barX, barY + barHeight)
        glEnd()

        healthPercent = max(0, player.health / player.maxHealth)
        healthWidth = barWidth * healthPercent

        if healthPercent > 0.6:
            glColor3f(0, 1, 0)
        elif healthPercent > 0.3:
            glColor3f(1, 1, 0)
        else:
            glColor3f(1, 0, 0)

        glBegin(GL_QUADS)
        glVertex2f(barX, barY)
        glVertex2f(barX + healthWidth, barY)
        glVertex2f(barX + healthWidth, barY + barHeight)
        glVertex2f(barX, barY + barHeight)
        glEnd()

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        self.restore3D()

    def drawDamageFlash(self, player):
        if player.damageFlashTime <= 0:
            return

        alpha = player.damageFlashTime / player.damageFlashDuration

        self.setup2D()

        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glColor4f(1, 0, 0, alpha * 0.3)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(self.width, 0)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()

        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)

        self.restore3D()

    def drawDoorPrompt(self, doorOpen):
        self.setup2D()
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        text = "Press E to Close Door" if doorOpen else "Press E to Open Door"
        self.drawPromptText(text, self.height // 2 + 100, (255, 255, 255))

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        self.restore3D()

    def drawHealthButtonPrompt(self, cooldown):
        self.setup2D()
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        if cooldown <= 0:
            text = "Press F to Regenerate Health"
            color = (0, 255, 0)
        else:
            text = f"Cooldown: {int(cooldown)}s"
            color = (255, 100, 100)

        self.drawPromptText(text, self.height // 2 + 100, color)

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        self.restore3D()

    def drawHealthButtonMessage(self, messageTime, messageDuration):
        alpha = min(1.0, messageTime / messageDuration)

        self.setup2D()
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)

        self.drawPromptText("Health Restored to 100%!", self.height // 2 - 50, (0, 255, 0), alpha)

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        self.restore3D()

    def drawPromptText(self, text, y, color, alpha=1.0):
        font = pygame.font.Font(None, 30)
        textSurface = font.render(text, True, color)
        textData = pygame.image.tostring(textSurface, "RGBA", True)

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, textSurface.get_width(), textSurface.get_height(), 0, GL_RGBA, GL_UNSIGNED_BYTE, textData)

        glColor4f(1, 1, 1, alpha)
        tw, th = textSurface.get_width(), textSurface.get_height()
        tx = self.width // 2 - tw // 2

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(tx, y)
        glTexCoord2f(1, 0); glVertex2f(tx + tw, y)
        glTexCoord2f(1, 1); glVertex2f(tx + tw, y + th)
        glTexCoord2f(0, 1); glVertex2f(tx, y + th)
        glEnd()

        glDeleteTextures([texture])
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)

    def setup2D(self):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

    def restore3D(self):
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def showMenu(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Background
        self.setup2D()
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glDisable(GL_FOG)

        glColor3f(0.098, 0.098, 0.196)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(self.width, 0)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()

        self.restore3D()

        # Create menu surface
        tempSurface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        font_title = pygame.font.Font(None, 74)
        font_button = pygame.font.Font(None, 48)

        title = font_title.render("Python 3D Game", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.width // 2, self.height // 2 - 100))

        start_text = font_button.render("Start Game", True, (255, 255, 255))
        start_rect = start_text.get_rect(center=(self.width // 2, self.height // 2))
        start_button_rect = pygame.Rect(start_rect.x - 20, start_rect.y - 10, start_rect.width + 40, start_rect.height + 20)

        quit_text = font_button.render("Quit Game", True, (255, 255, 255))
        quit_rect = quit_text.get_rect(center=(self.width // 2, self.height // 2 + 80))
        quit_button_rect = pygame.Rect(quit_rect.x - 20, quit_rect.y - 10, quit_rect.width + 40, quit_rect.height + 20)

        mouse_pos = pygame.mouse.get_pos()

        start_color = (50, 128, 50) if start_button_rect.collidepoint(mouse_pos) else (40, 100, 40)
        quit_color = (128, 50, 50) if quit_button_rect.collidepoint(mouse_pos) else (100, 40, 40)

        pygame.draw.rect(tempSurface, start_color, start_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), start_button_rect, 2, border_radius=10)
        pygame.draw.rect(tempSurface, quit_color, quit_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), quit_button_rect, 2, border_radius=10)

        tempSurface.blit(title, title_rect)
        tempSurface.blit(start_text, start_rect)
        tempSurface.blit(quit_text, quit_rect)

        self.renderSurfaceToScreen(tempSurface)
        pygame.display.flip()

        return start_button_rect, quit_button_rect

    def showGameOverMenu(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # Background
        self.setup2D()
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glDisable(GL_FOG)

        glColor3f(0.1, 0.0, 0.0)
        glBegin(GL_QUADS)
        glVertex2f(0, 0)
        glVertex2f(self.width, 0)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()

        self.restore3D()

        # Create game over surface
        tempSurface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        font_title = pygame.font.Font(None, 100)
        font_button = pygame.font.Font(None, 48)

        title = font_title.render("GAME OVER", True, (255, 50, 50))
        title_rect = title.get_rect(center=(self.width // 2, self.height // 2 - 100))

        restart_text = font_button.render("Restart Game", True, (255, 255, 255))
        restart_rect = restart_text.get_rect(center=(self.width // 2, self.height // 2))
        restart_button_rect = pygame.Rect(restart_rect.x - 20, restart_rect.y - 10, restart_rect.width + 40, restart_rect.height + 20)

        quit_text = font_button.render("Quit Game", True, (255, 255, 255))
        quit_rect = quit_text.get_rect(center=(self.width // 2, self.height // 2 + 80))
        quit_button_rect = pygame.Rect(quit_rect.x - 20, quit_rect.y - 10, quit_rect.width + 40, quit_rect.height + 20)

        mouse_pos = pygame.mouse.get_pos()

        restart_color = (50, 128, 50) if restart_button_rect.collidepoint(mouse_pos) else (40, 100, 40)
        quit_color = (128, 50, 50) if quit_button_rect.collidepoint(mouse_pos) else (100, 40, 40)

        pygame.draw.rect(tempSurface, restart_color, restart_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), restart_button_rect, 2, border_radius=10)
        pygame.draw.rect(tempSurface, quit_color, quit_button_rect, border_radius=10)
        pygame.draw.rect(tempSurface, (255, 255, 255), quit_button_rect, 2, border_radius=10)

        tempSurface.blit(title, title_rect)
        tempSurface.blit(restart_text, restart_rect)
        tempSurface.blit(quit_text, quit_rect)

        self.renderSurfaceToScreen(tempSurface)
        pygame.display.flip()

        return restart_button_rect, quit_button_rect

    def renderSurfaceToScreen(self, surface):
        textureData = pygame.image.tostring(surface, "RGBA", True)

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, self.width, self.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, textureData)

        self.setup2D()

        glColor3f(1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(0, 0)
        glTexCoord2f(1, 0); glVertex2f(self.width, 0)
        glTexCoord2f(1, 1); glVertex2f(self.width, self.height)
        glTexCoord2f(0, 1); glVertex2f(0, self.height)
        glEnd()

        self.restore3D()

        glDeleteTextures([texture])
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)
