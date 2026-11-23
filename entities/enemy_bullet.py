import pyxel
from .particle import Particle  # 破壊時particle
from constants import GRAVITY, TERMINAL_VELOCITY
from collision import get_tile_type, in_collision, push_back
from constants import TILE_SPIKE, TILE_WALL, TILE_ROAD

# 弾クラス
class Enemy_Bullet:
    #定数

    # 弾を初期化してゲームに登録する
    def __init__(self, game, x, y, dx, dy, dir, type):
        self.game = game
        self.x = x
        self.y = y
        self.dx = dx        # x方向の移動量
        self.dy = dy        # y方向の移動量
        self.dir = dir      # 敵の向き
        self.type = type    # 0:等速直進 1:放物線 2:等速直進(大) 3:スプレッド弾(着弾時)
        self.bullet_speed = 1.5           # 弾のspeed
        self.life_time = 0  # 生存時間
        self.is_alive = True
        self.is_spBom = False
        self.is_spBomOnce = False
        self.hit_area = (2, 2, 5, 5)  # 当たり判定領域

     # 弾にダメージを与える
    def add_damage(self):
        # パーティクル出す
        for i in range(10):
            self.game.particles.append(
                Particle(self.game, self.x + 4, self.y + 4, self.dir,0)
            )
        # 弾をリストから削除する
        if self in self.game.enemy_bullets:    # 敵の弾リストに登録されている時
            self.game.enemy_bullets.remove(self)
#        self.is_spBom = True
#        print(self.is_spBom)
#
    def add_damage_s(self):
        # スプレッド弾を出す
#        print(self.is_spBom)
        self.game.enemy_bullets.append(
            Enemy_Bullet(self.game, self.x, self.y, 0, 0, self.dir, 3)
        )

   # 弾を更新する
    def update(self):
        # 0:等速直進
        if self.type == 0:
            self.is_spBom = True
            # 位置を更新する
            self.x += self.dx * self.bullet_speed * self.dir
            self.y += self.dy * self.bullet_speed
        # 1:放物線
        elif self.type == 1:
             # 重力を加算して放物線にする
            self.dy = min(self.dy + GRAVITY, TERMINAL_VELOCITY)
            # 座標を更新
            self.x += self.dx * self.dir
            self.y += self.dy
        # 2:等速直進(大)
        elif self.type == 2:
            # 当たり判定領域
            self.hit_area = (1, 1, 6, 6)
            # 位置を更新する
            self.x += self.dx * self.bullet_speed * self.dir
            self.y += self.dy * self.bullet_speed
        # 3:スプレッド弾(着弾時)
        elif self.type == 3:
            #生存時間カウント
            self.life_time += 1
            # 当たり判定領域
            self.hit_area = (3, 3, 12, 12)

            # 寿命
            print(self.life_time)
#            self.is_alive = False
            if self.life_time >= 20:
                print("!!!")
                self.is_alive = False
            # スプレッド弾は壁に当たっても即消滅しないよう、ここで update を抜ける
            return

        # タイルとの当たり判定
        for i in [1, 6]:
            for j in [1, 6]:
                x = self.x + j
                y = self.y + i
                tile_type = get_tile_type(x, y)
                if tile_type == TILE_SPIKE:  # トゲ又に触れた時
                    self.add_damage()
 #                   return

                if tile_type == TILE_WALL:  # 壁に触れた時
                    if self.is_spBom == True:
                        if self.is_spBomOnce == False:
                            self.add_damage_s()
                            self.add_damage()
                            self.is_spBomOnce = True
                            return
                    else:
                        self.add_damage()
                        return

    # 弾を描画する
    def draw(self):
        if self.type == 3:
            pyxel.blt(self.x - 4, self.y - 4, 0, 48, 40, 16, 16, 0)
#            pyxel.circ(self.x + 4, self.y + 4, 6, 7)
        elif self.type == 2:
            pyxel.blt(self.x, self.y, 0, 24, 16, 8, 8, 0)
        else:
            pyxel.blt(self.x, self.y, 0, 0, 16, 8, 8, 0)
