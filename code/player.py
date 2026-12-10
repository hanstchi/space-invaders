import pygame
from laser import Laser
from resources import load_image
from settings import (SCREEN_WIDTH, PLAYER_MAX_HP, PLAYER_SPEED, INVINCIBLE_TIME,
                      BLINK_INTERVAL, WEAPONS)


class Player(pygame.sprite.Sprite):
	def __init__(self, pos):
		super().__init__()
		self.base_image = load_image('player')
		self.image = self.base_image.copy()
		self.rect = self.image.get_rect(midbottom=pos)
		self.x = float(self.rect.x)

		self.max_hp = PLAYER_MAX_HP
		self.hp = PLAYER_MAX_HP
		self.is_invincible = False
		self.inv_timer = 0            # 剩餘無敵時間），暫停時不會減少

		self.unlocked_weapons = [1]
		self.current_weapon = 1
		self.shoot_cd = 0             # 剩餘射擊冷卻

		self.lasers = pygame.sprite.Group()

	# ---------- 血量 ----------
	def take_damage(self, amount):
		"""扣血並進入無敵。無敵中或已陣亡則不扣，回傳是否真的扣到血。"""
		if self.is_invincible or self.hp <= 0:
			return False
		self.hp = max(0, self.hp - amount)
		self.is_invincible = True
		self.inv_timer = INVINCIBLE_TIME
		return True

	def heal(self, amount):
		self.hp = min(self.max_hp, self.hp + amount)

	# 武器
	def unlock_weapons(self, weapons):
		for w in weapons:
			if w not in self.unlocked_weapons:
				self.unlocked_weapons.append(w)
		self.unlocked_weapons.sort()

	def switch_weapon(self, number):
		if number in self.unlocked_weapons:
			self.current_weapon = number
			return True
		return False

	def fire(self):
		weapon = WEAPONS[self.current_weapon]
		for dx in weapon['dx']:
			self.lasers.add(Laser(self.rect.midtop, dx, -weapon['speed'], weapon['damage'],
			                      weapon['color'], weapon['size']))
		self.shoot_cd = weapon['cooldown']

	# ---------- 每幀更新 ----------
	def move(self, dt, keys):
		direction = 0
		if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
			direction += 1
		if keys[pygame.K_LEFT] or keys[pygame.K_a]:
			direction -= 1
		self.x += direction * PLAYER_SPEED * dt / 1000
		self.x = max(0, min(SCREEN_WIDTH - self.rect.width, self.x))
		self.rect.x = round(self.x)

	def update_timers(self, dt):
		self.shoot_cd = max(0, self.shoot_cd - dt)
		if self.is_invincible:
			self.inv_timer -= dt
			if self.inv_timer <= 0:
				self.inv_timer = 0
				self.is_invincible = False

		# 無敵時用 set_alpha 做閃爍
		if self.is_invincible and (self.inv_timer // BLINK_INTERVAL) % 2 == 0:
			self.image.set_alpha(60)
		else:
			self.image.set_alpha(255)

	def update(self, dt, keys, can_shoot=True):
		"""回傳這一幀是否有開火。"""
		self.move(dt, keys)
		self.update_timers(dt)
		self.lasers.update(dt)

		if can_shoot and keys[pygame.K_SPACE] and self.shoot_cd <= 0:
			self.fire()
			return True
		return False
