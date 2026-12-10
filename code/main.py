import random
import sys

import pygame

from alien import Alien, Boss, Explosion
from hud import draw_hud, PAUSE_BUTTON_RECT, weapon_icon_rect
from laser import Laser
from player import Player
from resources import draw_text
from settings import (asset, SCREEN_WIDTH, SCREEN_HEIGHT, FPS, MAX_DT, BG_COLOR,
                      COUNTDOWN_TIME, STAGE_CLEAR_HEAL, DAMAGE_ENEMY_LASER,
                      DAMAGE_COLLISION, DAMAGE_BREACH, ENEMY_CODES, ALIEN_X_GAP,
                      ALIEN_Y_GAP, ALIEN_TOP, ENEMY_LASER_COLOR, STAGES, WEAPONS)

# ---------- 遊戲狀態 ----------
MENU = 'MENU'
HOW_TO_PLAY = 'HOW_TO_PLAY'
COUNTDOWN = 'COUNTDOWN'
PLAYING = 'PLAYING'
PAUSED = 'PAUSED'
RESULT = 'RESULT'

MENU_ITEMS = ['START', 'HOW TO PLAY', 'SOUND', 'QUIT']

# ---------- 當次執行保留的設定（重玩時不重置）----------
high_score = 0
audio_enabled = True


class Audio:
	"""集中管理音效；audio_enabled 關閉時把所有音量設為 0。"""

	VOLUMES = {'music': 0.2, 'laser': 0.4, 'explosion': 0.3}

	def __init__(self):
		self.sounds = {}
		try:
			if not pygame.mixer.get_init():
				pygame.mixer.init()
			for name in self.VOLUMES:
				self.sounds[name] = pygame.mixer.Sound(asset('audio', name + '.wav'))
		except pygame.error:
			self.sounds = {}   # 沒有音效裝置也能玩
		self.apply_volume()
		if 'music' in self.sounds:
			self.sounds['music'].play(loops=-1)

	def apply_volume(self):
		for name, sound in self.sounds.items():
			sound.set_volume(self.VOLUMES[name] if audio_enabled else 0)

	def play(self, name):
		if audio_enabled and name in self.sounds:
			self.sounds[name].play()


class Game:
	def __init__(self, screen, rng=None):
		self.screen = screen
		self.rng = rng or random.Random()
		self.audio = Audio()
		self.running = True
		self.game_state = MENU
		self.menu_index = 0
		self.reset_run()

	# =============== 流程控制 ===============
	def reset_run(self):
		"""完全重置一局（保留 high_score 與 audio_enabled）。"""
		self.player = pygame.sprite.GroupSingle(Player((SCREEN_WIDTH / 2, SCREEN_HEIGHT - 6)))
		self.aliens = pygame.sprite.Group()
		self.alien_lasers = pygame.sprite.Group()
		self.boss = pygame.sprite.GroupSingle()
		self.effects = pygame.sprite.Group()
		self.score = 0
		self.elapsed_time = 0          # 只在 PLAYING 時累加
		self.stage_index = 0
		self.wave_index = 0
		self.boss_spawned = False
		self.victory = False
		self.paused_from = None
		self.new_weapon = None
		self.start_stage(0)

	def start_run(self):
		self.reset_run()
		self.game_state = COUNTDOWN

	@property
	def stage(self):
		return STAGES[self.stage_index]

	def start_stage(self, index):
		self.stage_index = index
		self.wave_index = 0
		self.boss_spawned = False
		self.alien_lasers.empty()
		self.player.sprite.lasers.empty()
		self.boss.empty()

		player = self.player.sprite
		before = set(player.unlocked_weapons)
		player.unlock_weapons(self.stage['weapons'])
		unlocked = sorted(set(player.unlocked_weapons) - before)
		self.new_weapon = unlocked[-1] if unlocked else None

		self.spawn_wave()
		self.countdown_timer = COUNTDOWN_TIME

## DS-16、DS-20
	def spawn_wave(self):
		self.aliens.empty()
		self.alien_direction = 1
		self.enemy_fire_timer = self.stage['fire_interval']
		rows = self.stage['waves'][self.wave_index]
		cols = max(len(row) for row in rows)
		total_width = (cols - 1) * ALIEN_X_GAP + 40
		x_offset = (SCREEN_WIDTH - total_width) / 2
		for row_index, row in enumerate(rows):
			for col_index, code in enumerate(row):
				if code not in ENEMY_CODES:
					continue
				kind, image = ENEMY_CODES[code]
				x = x_offset + col_index * ALIEN_X_GAP
				y = ALIEN_TOP + row_index * ALIEN_Y_GAP
				self.aliens.add(Alien(kind, image, x, y))

	def spawn_boss(self):
		self.boss.add(Boss())
		self.boss_spawned = True
		self.enemy_fire_timer = self.stage['fire_interval']

	def end_run(self, victory):
		global high_score
		self.victory = victory
		high_score = max(high_score, self.score)
		self.game_state = RESULT

	def check_outcome(self):
		"""每幀碰撞後呼叫。失敗一定在勝利判定之前。"""
		if self.player.sprite.hp <= 0:
			self.end_run(victory=False)
			return
		if self.aliens or self.boss:
			return

		if self.wave_index + 1 < len(self.stage['waves']):
			self.wave_index += 1
			self.spawn_wave()
		elif self.stage['boss'] and not self.boss_spawned:
			self.spawn_boss()
		elif self.stage_index + 1 < len(STAGES):
			self.player.sprite.heal(STAGE_CLEAR_HEAL)
			self.start_stage(self.stage_index + 1)
			self.game_state = COUNTDOWN
		else:
			self.end_run(victory=True)

	# =============== 按鈕（滑鼠點擊）===============
	def buttons(self):
		
		cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2

		def button(action, label, center, width=240):
			return (action, label, pygame.Rect(0, 0, width, 40).move(center[0] - width // 2, center[1] - 20))

		if self.game_state == MENU:
			labels = {'SOUND': f'SOUND: {"ON" if audio_enabled else "OFF"}'}
			return [button(item, labels.get(item, item), (cx, 280 + i * 50))
			        for i, item in enumerate(MENU_ITEMS)]
		if self.game_state == HOW_TO_PLAY:
			return [button('MENU', 'BACK', (cx, 540), 160)]
		if self.game_state == PAUSED:
			return [button('RESUME', 'RESUME', (cx, cy + 45)),
			        button('MENU', 'MAIN MENU', (cx, cy + 100))]
		if self.game_state == RESULT:
			return [button('RESTART', 'PLAY AGAIN', (cx, 460)),
			        button('MENU', 'MAIN MENU', (cx, 515))]
		if self.game_state in (COUNTDOWN, PLAYING):
			hud = [('PAUSE', '', PAUSE_BUTTON_RECT)]
			hud += [(f'WEAPON_{n}', '', weapon_icon_rect(i)) for i, n in enumerate(sorted(WEAPONS))]
			return hud
		return []

	def button_at(self, pos):
		for action, _, rect in self.buttons():
			if rect.collidepoint(pos):
				return action
		return None

	def do_action(self, action):
		"""鍵盤和滑鼠最後都在，兩種操作行為一致。"""
		global audio_enabled
		if action == 'START' or action == 'RESTART':
			self.start_run()
		elif action == 'HOW TO PLAY':
			self.game_state = HOW_TO_PLAY
		elif action == 'SOUND':
			audio_enabled = not audio_enabled
			self.audio.apply_volume()
		elif action == 'QUIT':
			self.running = False
		elif action == 'MENU':
			self.game_state = MENU
		elif action == 'PAUSE':
			self.paused_from = self.game_state
			self.game_state = PAUSED
		elif action == 'RESUME':
			self.game_state = self.paused_from
		elif action.startswith('WEAPON_'):
			self.player.sprite.switch_weapon(int(action[-1]))

	# =============== 輸入 ===============
	def handle_event(self, event):
		if event.type == pygame.QUIT:
			self.running = False
		elif event.type == pygame.MOUSEMOTION:
			# 滑鼠移到選單項目上就選取它
			if self.game_state == MENU:
				action = self.button_at(event.pos)
				if action in MENU_ITEMS:
					self.menu_index = MENU_ITEMS.index(action)
		elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
			action = self.button_at(event.pos)
			if action:
				self.do_action(action)
		elif event.type == pygame.KEYDOWN:
			self.handle_key(event.key)

	def handle_key(self, key):
		if self.game_state == MENU:
			if key in (pygame.K_UP, pygame.K_w):
				self.menu_index = (self.menu_index - 1) % len(MENU_ITEMS)
			elif key in (pygame.K_DOWN, pygame.K_s):
				self.menu_index = (self.menu_index + 1) % len(MENU_ITEMS)
			elif key in (pygame.K_RETURN, pygame.K_SPACE):
				self.do_action(MENU_ITEMS[self.menu_index])

		elif self.game_state == HOW_TO_PLAY:
			if key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE, pygame.K_BACKSPACE):
				self.do_action('MENU')

		elif self.game_state in (COUNTDOWN, PLAYING):
			if key == pygame.K_ESCAPE:
				self.do_action('PAUSE')
			elif key in (pygame.K_1, pygame.K_2, pygame.K_3):
				self.do_action(f'WEAPON_{key - pygame.K_0}')

		elif self.game_state == PAUSED:
			if key == pygame.K_ESCAPE:
				self.do_action('RESUME')
			elif key == pygame.K_m:
				self.do_action('MENU')

		elif self.game_state == RESULT:
			if key == pygame.K_r:
				self.do_action('RESTART')
			elif key in (pygame.K_ESCAPE, pygame.K_m):
				self.do_action('MENU')

	# =============== 更新 ===============
	def update(self, dt, keys):
		if self.game_state == COUNTDOWN:
			self.player.sprite.update(dt, keys, can_shoot=False)
			self.effects.update(dt)
			self.countdown_timer -= dt
			if self.countdown_timer <= 0:
				self.game_state = PLAYING
		elif self.game_state == PLAYING:
			self.update_playing(dt, keys)
		# MENU / HOW_TO_PLAY / PAUSED / RESULT：所有實體與計時器都不動

	def update_playing(self, dt, keys):
		self.elapsed_time += dt
		if self.player.sprite.update(dt, keys, can_shoot=True):
			self.audio.play('laser')

		self.update_aliens(dt)
		if self.boss:
			for laser in self.boss.sprite.update(dt):
				self.alien_lasers.add(laser)
		self.alien_lasers.update(dt)
		self.effects.update(dt)

		self.collision_checks()
		self.check_outcome()

	def update_aliens(self, dt):
		if not self.aliens:
			return
		dx = self.alien_direction * self.stage['speed'] * dt / 1000
		for alien in self.aliens:
			alien.move(dx, 0)
		self.aliens.update(dt)

		sprites = self.aliens.sprites()
		if self.alien_direction == 1 and max(a.rect.right for a in sprites) >= SCREEN_WIDTH:
			self.alien_direction = -1
			self.drop_aliens()
		elif self.alien_direction == -1 and min(a.rect.left for a in sprites) <= 0:
			self.alien_direction = 1
			self.drop_aliens()

		self.enemy_fire_timer -= dt
		if self.enemy_fire_timer <= 0:
			self.enemy_fire_timer = self.stage['fire_interval']
			shooter = self.rng.choice(self.aliens.sprites())
			self.alien_lasers.add(Laser(shooter.rect.midbottom, 0, self.stage['laser_speed'],
			                            DAMAGE_ENEMY_LASER, ENEMY_LASER_COLOR, (4, 16)))

	def drop_aliens(self):
		for alien in self.aliens:
			alien.move(0, self.stage['drop'])

	def damage_player(self, amount):
		if self.player.sprite.take_damage(amount):
			self.audio.play('explosion')
			self.effects.add(Explosion(self.player.sprite.rect.center, 30, (255, 80, 80)))

	def destroy_enemy(self, enemy, radius=24):
		self.score += enemy.value
		self.effects.add(Explosion(enemy.rect.center, radius))
		self.audio.play('explosion')
		enemy.kill()

	def collision_checks(self):
		player = self.player.sprite

		# 玩家子彈 → 敵人 / 母艦
		for laser in player.lasers.sprites():
			hit = pygame.sprite.spritecollideany(laser, self.aliens)
			if hit:
				laser.kill()
				if hit.hit(laser.damage):
					self.destroy_enemy(hit)
				continue
			if self.boss and laser.rect.colliderect(self.boss.sprite.rect):
				laser.kill()
				boss = self.boss.sprite
				if boss.hit(laser.damage):
					self.destroy_enemy(boss, radius=70)

		# 敵彈 → 玩家
		for laser in pygame.sprite.spritecollide(player, self.alien_lasers, True):
			self.damage_player(laser.damage)

		# 敵機撞到玩家、或突破底線
		for alien in self.aliens.sprites():
			if alien.rect.colliderect(player.rect):
				alien.kill()
				self.effects.add(Explosion(alien.rect.center))
				self.damage_player(DAMAGE_COLLISION)
			elif alien.rect.top >= SCREEN_HEIGHT:
				alien.kill()
				self.damage_player(DAMAGE_BREACH)

	# =============== 繪製 ===============
	def draw(self):
		self.screen.fill(BG_COLOR)
		if self.game_state == MENU:
			self.draw_menu()
		elif self.game_state == HOW_TO_PLAY:
			self.draw_how_to_play()
		elif self.game_state == RESULT:
			self.draw_result()
		else:
			self.draw_world()
			if self.game_state == COUNTDOWN:
				self.draw_countdown()
			elif self.game_state == PAUSED:
				self.draw_pause()

	def draw_world(self):
		player = self.player.sprite
		player.lasers.draw(self.screen)
		self.player.draw(self.screen)
		self.aliens.draw(self.screen)
		self.boss.draw(self.screen)
		self.alien_lasers.draw(self.screen)
		self.effects.draw(self.screen)
		draw_hud(self.screen, player, self.stage_index + 1, self.score, self.boss.sprite)

	def draw_overlay(self, alpha=150):
		shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
		shade.fill((0, 0, 0, alpha))
		self.screen.blit(shade, (0, 0))

	def draw_menu(self):
		cx = SCREEN_WIDTH // 2
		draw_text(self.screen, 'SPACE INVADERS', 20, 'white', center=(cx, 130))
		draw_text(self.screen, 'MOTHERSHIP ASSAULT', 10, (255, 170, 60), center=(cx, 185))
		for i, (action, label, button_rect) in enumerate(self.buttons()):
			selected = i == self.menu_index
			color = 'white' if selected else (130, 130, 130)
			rect = draw_text(self.screen, label, 10, color, center=button_rect.center)
			if selected:  # Pixeled 字型沒有 > <，改用三角形當游標
				y = rect.centery - 2
				pygame.draw.polygon(self.screen, color, [(rect.left - 22, y - 6), (rect.left - 22, y + 6), (rect.left - 12, y)])
				pygame.draw.polygon(self.screen, color, [(rect.right + 22, y - 6), (rect.right + 22, y + 6), (rect.right + 12, y)])
		draw_text(self.screen, 'CLICK  OR  UP / DOWN + ENTER', 6, (130, 130, 130), center=(cx, 520))
		if high_score:
			draw_text(self.screen, f'HIGH SCORE {high_score}', 8, (240, 200, 60), center=(cx, 555))

	def draw_how_to_play(self):
		cx = SCREEN_WIDTH // 2
		draw_text(self.screen, 'HOW TO PLAY', 16, 'white', center=(cx, 70))
		lines = [
			('LEFT / RIGHT', 'MOVE'),
			('SPACE', 'FIRE'),
			('1  2  3', 'SWITCH WEAPON'),
			('ESC', 'PAUSE'),
			('MOUSE', 'CLICK BUTTONS / ICONS'),
		]
		for i, (key, action) in enumerate(lines):
			y = 140 + i * 36
			draw_text(self.screen, key, 8, (120, 220, 255), midright=(cx - 20, y))
			draw_text(self.screen, action, 8, 'white', midleft=(cx + 20, y))

		y = 320
		for number, weapon in WEAPONS.items():
			unlock = {1: 'START', 2: 'STAGE 2', 3: 'STAGE 3'}[number]
			text = f'{number} {weapon["name"]}  DMG {weapon["damage"]}  ({unlock})'
			draw_text(self.screen, text, 8, weapon['color'], center=(cx, y))
			y += 32
		draw_text(self.screen, 'HIT -20 HP   BOSS SHOT -25 HP', 8, (255, 120, 120), center=(cx, 430))
		draw_text(self.screen, 'CLEAR STAGE 1 / 2: +20 HP', 8, (90, 220, 110), center=(cx, 462))
		self.draw_buttons()

	def draw_countdown(self):
		cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
		self.draw_overlay(110)
		draw_text(self.screen, f'STAGE {self.stage_index + 1}', 16, 'white', center=(cx, cy - 90))
		draw_text(self.screen, self.stage['name'], 10, (255, 170, 60), center=(cx, cy - 45))
		seconds = max(1, int(self.countdown_timer // 1000) + 1)
		draw_text(self.screen, seconds, 30, 'white', center=(cx, cy + 25))
		if self.new_weapon:
			name = WEAPONS[self.new_weapon]['name']
			draw_text(self.screen, f'NEW WEAPON: {name}  [{self.new_weapon}]', 8,
			          WEAPONS[self.new_weapon]['color'], center=(cx, cy + 100))

	def draw_pause(self):
		cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
		self.draw_overlay(170)
		draw_text(self.screen, 'PAUSED', 20, 'white', center=(cx, cy - 50))
		self.draw_buttons()
		draw_text(self.screen, 'ESC  RESUME     M  MAIN MENU', 6, (150, 150, 150), center=(cx, cy + 150))

	def draw_result(self):
		cx = SCREEN_WIDTH // 2
		if self.victory:
			draw_text(self.screen, 'MISSION COMPLETE', 18, (90, 220, 110), center=(cx, 150))
		else:
			draw_text(self.screen, 'MISSION FAILED', 18, (235, 70, 70), center=(cx, 150))
		seconds = int(self.elapsed_time // 1000)
		rows = [
			('SCORE', self.score),
			('TIME', f'{seconds // 60:02d}:{seconds % 60:02d}'),
			('HIGH SCORE', high_score),
		]
		for i, (label, value) in enumerate(rows):
			y = 260 + i * 45
			draw_text(self.screen, label, 10, (180, 180, 180), midright=(cx - 20, y))
			draw_text(self.screen, value, 10, 'white', midleft=(cx + 20, y))
		self.draw_buttons()
		draw_text(self.screen, 'R  PLAY AGAIN     ESC  MAIN MENU', 6, (150, 150, 150), center=(cx, 565))

	def draw_buttons(self):
		"""畫出有文字的按鈕；滑鼠停在上面時反白。"""
		mouse = pygame.mouse.get_pos() if pygame.mouse.get_focused() else (-1, -1)
		for _, label, rect in self.buttons():
			if not label:
				continue
			hover = rect.collidepoint(mouse)
			pygame.draw.rect(self.screen, (70, 70, 90) if hover else (40, 40, 50), rect, border_radius=6)
			pygame.draw.rect(self.screen, 'white' if hover else (120, 120, 140), rect, 2, border_radius=6)
			draw_text(self.screen, label, 8, 'white', center=(rect.centerx, rect.centery - 2))


def main():
	pygame.init()
	screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
	pygame.display.set_caption('Space Invaders: Mothership Assault')
	clock = pygame.time.Clock()
	game = Game(screen)

	while game.running:
		dt = min(clock.tick(FPS), MAX_DT)
		for event in pygame.event.get():
			game.handle_event(event)
		game.update(dt, pygame.key.get_pressed())
		game.draw()
		pygame.display.flip()

	pygame.quit()
	sys.exit()


if __name__ == '__main__':
	main()
