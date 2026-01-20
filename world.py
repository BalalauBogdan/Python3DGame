import random


class World:
    def __init__(self):
        self.cubes = []
        self.safeHousePos = [20, 0, 20]
        self.safeHouseSize = [6, 5, 6]
        self.doorOpen = False
        self.doorCooldown = 0
        self.healthButtonCooldown = 0
        self.healthButtonResetTime = 30

    def generate(self):
        self.cubes = []
        for i in range(10):
            x = random.uniform(-40, 40)
            z = random.uniform(-40, 40)
            width = random.uniform(2, 5)
            depth = random.uniform(2, 5)
            height = random.uniform(2, 8)
            r = random.uniform(0.6, 0.9)
            g = random.uniform(0.6, 0.9)
            b = random.uniform(0.6, 0.9)
            self.cubes.append({
                'pos': [x, height/2, z],
                'size': [width, height, depth],
                'color': [r, g, b]
            })

    def update(self, dt):
        if self.doorCooldown > 0:
            self.doorCooldown -= dt
        if self.healthButtonCooldown > 0:
            self.healthButtonCooldown -= dt

    def toggleDoor(self, playerPos):
        if self.isPlayerNearDoor(playerPos):
            self.doorOpen = not self.doorOpen
            self.doorCooldown = 0.5

    def activateHealthButton(self, playerPos):
        if self.isPlayerNearHealthButton(playerPos) and self.healthButtonCooldown <= 0:
            self.healthButtonCooldown = self.healthButtonResetTime
            return True
        return False

    def isPlayerNearDoor(self, playerPos):
        doorZ = self.safeHousePos[2] + self.safeHouseSize[2]/2
        doorX = self.safeHousePos[0]
        distX = abs(playerPos[0] - doorX)
        distZ = abs(playerPos[2] - doorZ)
        return distX < 2 and distZ < 3

    def isPlayerNearHealthButton(self, playerPos):
        buttonX = self.safeHousePos[0]
        buttonY = self.safeHousePos[1] + 2.5
        buttonZ = self.safeHousePos[2] - self.safeHouseSize[2]/2

        distX = abs(playerPos[0] - buttonX)
        distY = abs(playerPos[1] - buttonY)
        distZ = abs(playerPos[2] - buttonZ)

        return distX < 1.5 and distY < 2 and distZ < 2.5

    def isPlayerInSafeHouse(self, playerPos):
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        return (abs(playerPos[0] - x) < w/2 - 0.5 and
                abs(playerPos[2] - z) < d/2 - 0.5 and
                playerPos[1] < y + h)

    def canPlayerMove(self, oldPos, newPos):
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        doorWidth = 1.5
        doorHeight = 3

        oldX, oldZ = oldPos[0], oldPos[2]
        newX, newZ, newY = newPos[0], newPos[2], newPos[1]

        frontWallZ = z + d/2
        backWallZ = z - d/2
        leftWallX = x - w/2
        rightWallX = x + w/2

        atDoorLevel = newY < doorHeight

        wallBuffer = 0.3

        if abs(newZ - frontWallZ) < wallBuffer:
            if abs(newX - x) < w/2:
                if abs(newX - x) < doorWidth/2 and atDoorLevel and self.doorOpen:
                    return True
                return False

        if abs(newZ - backWallZ) < wallBuffer:
            if abs(newX - x) < w/2:
                return False

        if abs(newX - leftWallX) < wallBuffer:
            if abs(newZ - z) < d/2:
                return False

        if abs(newX - rightWallX) < wallBuffer:
            if abs(newZ - z) < d/2:
                return False

        return True

    def canEnemyMove(self, oldPos, newPos):
        x, y, z = self.safeHousePos
        w, h, d = self.safeHouseSize

        enemyBuffer = 1.0
        doorWidth = 1.5
        doorHeight = 3

        oldX, oldZ = oldPos
        newX, newY, newZ = newPos

        frontWallZ = z + d/2
        backWallZ = z - d/2
        leftWallX = x - w/2
        rightWallX = x + w/2

        atDoorLevel = newY < doorHeight

        if abs(newZ - frontWallZ) < enemyBuffer:
            if abs(newX - x) < w/2 + enemyBuffer:
                if abs(newX - x) < doorWidth/2 and atDoorLevel and self.doorOpen:
                    return True
                else:
                    return False

        if abs(newZ - backWallZ) < enemyBuffer:
            if abs(newX - x) < w/2 + enemyBuffer:
                return False

        if abs(newX - leftWallX) < enemyBuffer:
            if abs(newZ - z) < d/2 + enemyBuffer:
                return False

        if abs(newX - rightWallX) < enemyBuffer:
            if abs(newZ - z) < d/2 + enemyBuffer:
                return False

        return True
