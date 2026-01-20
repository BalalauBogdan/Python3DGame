import math
import random


class Enemy:
    def __init__(self, pos, size=None):
        if size is None:
            size = [1, 2, 1]
        self.pos = list(pos)
        self.health = 100
        self.maxHealth = 100
        self.size = size
        self.color = [0.8, 0.2, 0.2]
        self.alive = True
        self.moveSpeed = 5
        self.attackRange = 2.5
        self.attackDamage = 3
        self.attackCooldown = 0.8
        self.attackTimer = 0
        self.velocity = 0
        self.onGround = False

    def update(self, dt, playerPos, cubes, gravity, canEnterCallback):
        if not self.alive:
            return

        # Apply gravity
        self.velocity += gravity * dt
        self.pos[1] += self.velocity * dt

        # Ground collision
        groundSize = 50
        enemyHeight = self.size[1]

        if abs(self.pos[0]) <= groundSize and abs(self.pos[2]) <= groundSize:
            if self.pos[1] <= enemyHeight/2:
                self.pos[1] = enemyHeight/2
                self.velocity = 0
                self.onGround = True

        # Cube collision
        for cube in cubes:
            cx, cy, cz = cube['pos']
            w, h, d = cube['size']
            cubeTop = cy + h/2

            if (abs(self.pos[0] - cx) <= w/2 and
                abs(self.pos[2] - cz) <= d/2 and
                self.pos[1] - enemyHeight/2 <= cubeTop and
                self.pos[1] - enemyHeight/2 >= cubeTop - 1.0):
                self.pos[1] = cubeTop + enemyHeight/2
                self.velocity = 0
                self.onGround = True
                break

        # Move towards player
        toPlayerX = playerPos[0] - self.pos[0]
        toPlayerZ = playerPos[2] - self.pos[2]
        distToPlayer = math.sqrt(toPlayerX**2 + toPlayerZ**2)

        if distToPlayer > 0.5 and distToPlayer > self.attackRange:
            dirX = toPlayerX / distToPlayer
            dirZ = toPlayerZ / distToPlayer

            newX = self.pos[0] + dirX * self.moveSpeed * dt
            newZ = self.pos[2] + dirZ * self.moveSpeed * dt

            if canEnterCallback([self.pos[0], self.pos[2]], [newX, self.pos[1], newZ]):
                self.pos[0] = newX
                self.pos[2] = newZ

    def canAttack(self, playerPos, playerProtected):
        toPlayerX = playerPos[0] - self.pos[0]
        toPlayerY = playerPos[1] - self.pos[1]
        toPlayerZ = playerPos[2] - self.pos[2]
        dist = math.sqrt(toPlayerX**2 + toPlayerY**2 + toPlayerZ**2)

        return dist <= self.attackRange and not playerProtected

    def attack(self, dt):
        if self.attackTimer <= 0:
            self.attackTimer = self.attackCooldown
            return True
        else:
            self.attackTimer -= dt
            return False

    def takeDamage(self, damage):
        self.health -= damage
        if self.health <= 0:
            self.alive = False
            return True
        return False


class Particle:
    def __init__(self, pos, color, velocity_multiplier=1.0):
        self.pos = list(pos)
        self.velocity = [
            random.uniform(-1, 1) * velocity_multiplier,
            random.uniform(0.5, 2) * velocity_multiplier,
            random.uniform(-1, 1) * velocity_multiplier
        ]
        self.color = color
        self.lifetime = random.uniform(0.5, 1.5)
        self.maxLifetime = self.lifetime
        self.size = random.uniform(0.05, 0.15)

    def update(self, dt, gravity):
        self.lifetime -= dt

        if self.lifetime <= 0:
            return False

        # Update position
        self.pos[0] += self.velocity[0] * dt
        self.pos[1] += self.velocity[1] * dt
        self.pos[2] += self.velocity[2] * dt

        # Apply gravity
        self.velocity[1] += gravity * dt

        # Air resistance
        self.velocity[0] *= 0.95
        self.velocity[2] *= 0.95

        return True

    def getAlpha(self):
        return self.lifetime / self.maxLifetime
