"""頂端抬頭顯示器：玩家血條、關卡、分數、武器欄，以及 Boss 血條。"""
import pygame
from resources import draw_text
from settings import SCREEN_WIDTH, HUD_HEIGHT, WEAPONS

# HUD 上可以用滑鼠點的位置
PAUSE_BUTTON_RECT = pygame.Rect(SCREEN_WIDTH - 136, 6, 24, 24)


def weapon_icon_rect(index):
	return pygame.Rect(SCREEN_WIDTH - 100 + index * 30, 6, 24, 24)


def draw_pause_button(surface):
	rect = PAUSE_BUTTON_RECT
	pygame.draw.rect(surface, (50, 50, 50), rect)
	pygame.draw.rect(surface, (110, 110, 110), rect, 1)
	pygame.draw.rect(surface, 'white', (rect.x + 7, rect.y + 6, 3, 12))
	pygame.draw.rect(surface, 'white', (rect.x + 14, rect.y + 6, 3, 12))


def hp_color(ratio):
	if ratio > 0.5:
		return (90, 220, 110)
	if ratio > 0.25:
		return (240, 200, 60)
	return (235, 70, 70)


def draw_bar(surface, rect, ratio, color, border='white'):
	ratio = max(0, min(1, ratio))
	pygame.draw.rect(surface, (60, 60, 60), rect)
	fill = pygame.Rect(rect.x, rect.y, int(rect.width * ratio), rect.height)
	pygame.draw.rect(surface, color, fill)
	pygame.draw.rect(surface, border, rect, 1)

def draw_weapon_icon(surface, number, rect, unlocked, selected):
	color = WEAPONS[number]['color']
	if not unlocked:
		pygame.draw.rect(surface, (70, 70, 70), rect, 1)
		draw_text(surface, number, 8, (90, 90, 90), center=rect.center)
		return

	pygame.draw.rect(surface, (50, 50, 50), rect)
	pygame.draw.rect(surface, 'white' if selected else (110, 110, 110), rect, 2 if selected else 1)
	cx, cy = rect.centerx, rect.centery + 2
	if number == 1:
		pygame.draw.rect(surface, color, (cx - 1, cy - 7, 3, 10))
	elif number == 2:
		for dx in (-6, 0, 6):
			pygame.draw.line(surface, color, (cx, cy + 3), (cx + dx, cy - 7), 2)
	else:
		pygame.draw.rect(surface, color, (cx - 4, cy - 8, 9, 12))
	draw_text(surface, number, 6, 'white', topleft=(rect.x + 2, rect.y - 6))


def draw_hud(surface, player, stage_number, score, boss=None):
	pygame.draw.rect(surface, (15, 15, 25), (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
	pygame.draw.line(surface, (80, 80, 100), (0, HUD_HEIGHT), (SCREEN_WIDTH, HUD_HEIGHT))

	# 玩家血條
	draw_text(surface, 'HP', 8, 'white', midleft=(10, HUD_HEIGHT // 2 - 2))
	ratio = player.hp / player.max_hp
	draw_bar(surface, pygame.Rect(36, 12, 110, 12), ratio, hp_color(ratio))
	draw_text(surface, player.hp, 6, 'white', midleft=(152, HUD_HEIGHT // 2 - 2))

	# 關卡與分數
	draw_text(surface, f'STAGE {stage_number}', 8, 'white', midleft=(200, HUD_HEIGHT // 2 - 2))
	draw_text(surface, f'SCORE {score}', 8, 'white', midleft=(300, HUD_HEIGHT // 2 - 2))

	# 武器欄
	draw_pause_button(surface)
	for i, number in enumerate(sorted(WEAPONS)):
		draw_weapon_icon(surface, number, weapon_icon_rect(i),
		                 number in player.unlocked_weapons, number == player.current_weapon)

	# Boss 血條，只在母艦時顯示
	if boss is not None:
		bar = pygame.Rect(60, HUD_HEIGHT + 6, SCREEN_WIDTH - 120, 10)
		color = (255, 60, 200) if not boss.enraged else (255, 40, 40)
		draw_bar(surface, bar, boss.hp / boss.max_hp, color)
		draw_text(surface, 'BOSS', 6, color, midright=(bar.left - 6, bar.centery - 2))

