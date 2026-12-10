"""遊戲所有可調整的數值都集中在這裡。

改難度、改武器、加關卡，原則上只需要動這個檔案。
時間單位一律是毫秒（ms），速度單位是「像素 / 秒」。
"""
import os

# 專案根目錄（code/ 的上一層），讓遊戲從任何資料夾啟動都找得到素材
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def asset(*parts):
	return os.path.join(BASE_DIR, *parts)


# ---------- 畫面 ----------
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600
FPS = 60
MAX_DT = 50            # 單幀最多推進 50ms，避免拖動視窗後物件瞬移
HUD_HEIGHT = 36        # 頂端 HUD 區域高度
BG_COLOR = (30, 30, 30)

# ---------- 玩家 ----------
PLAYER_MAX_HP = 100
PLAYER_SPEED = 300           # px/s
INVINCIBLE_TIME = 1000       # 受擊後無敵時間
BLINK_INTERVAL = 100         # 無敵閃爍切換間隔
COUNTDOWN_TIME = 3000        # 每關開始前的倒數
STAGE_CLEAR_HEAL = 20        # 通過第 1、2 關回復的血量

# ---------- 傷害 ----------
DAMAGE_ENEMY_LASER = 20
DAMAGE_COLLISION = 20
DAMAGE_BREACH = 20
DAMAGE_BOSS_LASER = 25

# ---------- 武器 ----------
# dx：每發子彈的水平速度，有幾個值就一次射幾發
WEAPONS = {
	1: {'name': 'STANDARD', 'damage': 10, 'cooldown': 250, 'speed': 480,
	    'dx': [0], 'size': (4, 20), 'color': (255, 255, 255)},
	2: {'name': 'SPREAD', 'damage': 6, 'cooldown': 500, 'speed': 420,
	    'dx': [-140, 0, 140], 'size': (4, 14), 'color': (120, 220, 255)},
	3: {'name': 'HEAVY', 'damage': 25, 'cooldown': 800, 'speed': 360,
	    'dx': [0], 'size': (10, 26), 'color': (255, 170, 60)},
}

# ---------- 敵人 ----------
ENEMY_TYPES = {
	'normal': {'hp': 10, 'score': 100},
	'armored': {'hp': 30, 'score': 200},
}
# 波次排列用的字元 → (敵人種類, 圖片)；'.' 代表空位
ENEMY_CODES = {
	'r': ('normal', 'red'),
	'g': ('normal', 'green'),
	'a': ('armored', 'yellow'),
}
ALIEN_X_GAP = 60
ALIEN_Y_GAP = 44
ALIEN_TOP = HUD_HEIGHT + 30

# ---------- 頭目 ----------
BOSS_HP = 400
BOSS_SCORE = 1000
BOSS_ENRAGE_HP = 200          # 低於（含）這個血量進入狂暴
BOSS_SCALE = 3                # 用 extra.png 放大當母艦
BOSS_TOP = HUD_HEIGHT + 24
BOSS_SPEED = 120
BOSS_SPEED_ENRAGED = 180
BOSS_FIRE_INTERVAL = 1300
BOSS_FIRE_INTERVAL_ENRAGED = 600
BOSS_LASER_SPEED = 300
BOSS_FAN_DX = [-200, -100, 0, 100, 200]
BOSS_PATTERNS = ['single', 'single', 'fan']   # 依序輪替

ENEMY_LASER_COLOR = (255, 90, 90)
BOSS_LASER_COLOR = (255, 60, 200)

# ---------- 關卡 ----------
# speed：敵人橫移速度、drop：碰到邊緣往下掉的距離、
# fire_interval：多久射一發、laser_speed：敵彈速度、
# weapons：本關可用的武器、boss：清完波次後是否出現母艦
STAGES = [
	{
		'name': 'OUTER PERIMETER',
		'speed': 40, 'drop': 14, 'fire_interval': 1100, 'laser_speed': 280,
		'weapons': [1],
		'waves': [
			['rrrrrr',
			 'rrrrrr'],
			['gggggg',
			 'rrrrrr',
			 'rrrrrr'],
		],
		'boss': False,
	},
	{
		'name': 'COMET LINE',
		'speed': 60, 'drop': 16, 'fire_interval': 650, 'laser_speed': 340,
		'weapons': [1, 2],
		'waves': [
			['.a.aa.a.',
			 'gggggggg',
			 'rrrrrrrr'],
			['aaaaaaa',
			 'ggggggg',
			 'ggggggg'],
			['aaaaaaaa',
			 'agggggga',
			 'rrrrrrrr'],
		],
		'boss': False,
	},
	{
		'name': 'MOTHERSHIP',
		'speed': 70, 'drop': 16, 'fire_interval': 700, 'laser_speed': 340,
		'weapons': [1, 2, 3],
		'waves': [
			['agagaga',
			 'rrrrrrr'],
		],
		'boss': True,
	},
]
