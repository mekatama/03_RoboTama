import pyxel
from collision import in_collision, push_back
from .enemy_bullet import Enemy_Bullet  # enemyのBulletクラス 
from .particle import Particle          # 破壊時particle
from .item import Item                  # item

# 敵クラス(固定敵_攻撃なし)
class E_Boss_1:
    #定数
    ARMER = 3
    MOVE_RIGHT = 736    # 移動右端(96マス目 * 8ドット - 4マス目(boss幅) * 8ドット)
    MOVE_LEFT = 640     # 移動左端(80マス目 * 8ドット)
    FIRE1 = 10          # 攻撃間隔前半
    FIRE2 = 5           # 攻撃間隔後半
    enemy_bullets = []     # 敵の弾のリスト

    # 敵を初期化してゲームに登録する
    def __init__(self, game, x, y, type, dir):
        self.game = game
        self.x = x
        self.y = y - 16                 # 初期位置を画面外へ
        self.dx = 1
        self.dy = 1
        self.type = type
        self.dir = dir    
        self.fire_timer = 0             # 攻撃タイマー
        self.suki_timer = 0             # 攻撃の隙タイマー
        self.countMove = 0              # 移動制御用のカウント
        self.countShot = 4              # 弾数のカウント
        self.armor = E_Boss_1.ARMER     # 装甲
        self.isStart = False            # 
        self.isAtk = False              # 
        self.is_damaged = False         # ダメージを受けたかどうか
        self.isRise = False             # 上昇中flag
        self.hit_area = (0, 0, 32, 16)    # 当たり判定の領域 (x1,y1,x2,y2) 

    # 敵にダメージを与える
    def add_damage(self, power):
        self.armor -= power
        if self.armor <= 0:  # 
            # 爆発エフェクトを生成する
            self.game.particles.append(
                Particle(self.game, self.x + 4, self.y + 4, 0, 6)
            )
            # 爆発(ランダム)エフェクトを生成する
            for i in range(4):
                self.game.particles.append(
                    Particle(self.game, self.x + 8, self.y + 8, 0, 7)
                )
            # 破片
            num_particles = pyxel.rndi(3, 6) # 飛び散る数をランダムに
            for i in range(num_particles):
                self.game.particles.append(
                    Particle(self.game, self.x + 4, self.y + 8, 1, 9)
                )
            num_particles = pyxel.rndi(3, 6) # 飛び散る数をランダムに
            for i in range(num_particles):
                self.game.particles.append(
                    Particle(self.game, self.x + 4, self.y + 8, -1, 9)
                )
            # アイテムを生成する
            # ■■■■後からランダムにする■■■■
            self.game.items.append(
                Item(self.game, self.x, self.y, 1)
            )
            # BOSS1死亡flag立てる
            if self.game.isBoss1Kill == False:
                self.game.isBoss1Kill = True
            # 敵をリストから削除する
            if self in self.game.enemies:  # 敵リストに登録されている時
                self.game.enemies.remove(self)
            # スコアを加算する
    #        self.game.score += self.level * 10
        else:
            self.is_damaged = True
            # ダメージ音を再生する
#            pyxel.play(2, 1, resume=True)   # チャンネル2で割り込み再生させる
            return                          # 処理終了
    # 敵を更新する
    def update(self):
        self.countMove += 1
        # 移動単位
        self.dx = 1
        # 起動
        if self.game.player.x > 180 and self.isStart == False:
            self.isStart = True
        # 登場
        if self.countMove > 60 and self.isStart == True:
            self.y += self.dy
            if self.y > 40:
                self.dy = 0
                self.isAtk = True
        # 左右移動
        if self.y > 40:
            if self.x >= E_Boss_1.MOVE_RIGHT:   # ここは実測した値を入れる
                self.dir = -1
            elif self.x <= E_Boss_1.MOVE_LEFT:  # ここは実測した値を入れる
                self.dir = 1
            # 移動
            self.x += self.dx * self.dir

        # 攻撃flag
        if self.countShot < 0:
            self.isAtk = False
            # 隙の間隔
            if self.suki_timer > 0:
                self.suki_timer -= 1
            else:
                self.isAtk = True
                self.countShot = 4

        if self.isAtk == True:
            # 弾の発射タイマーが0になったら攻撃
            if self.fire_timer > 0:
                self.fire_timer -= 1
            else:  # 弾を発射する
                self.game.enemy_bullets.append(
                    Enemy_Bullet(self.game, self.x + 12, self.y + 12, 0, 1, self.dir, 0)
                )
                self.countShot -= 1
                # 攻撃タイマーをリセットする
                if self.armor > 10:
                    self.fire_timer = E_Boss_1.FIRE1
                    self.suki_timer = E_Boss_1.FIRE1
                elif self.armor <= 10:
                    self.fire_timer = E_Boss_1.FIRE2
                    self.suki_timer = E_Boss_1.FIRE2
            """
            # 隙の間隔
            if self.suki_timer > 0:
                self.suki_timer -= 1
            else:
                self.isAtk = True
                # タイマーをリセットする
                if self.armor > 10:
                    self.suki_timer = 20
                elif self.armor <= 10:
                    self.suki_timer = 10
            """
#            if self.countShot > 0:
#                self.countShot -= 1
#            else:

    # 敵を描画する
    def draw(self):
        # 4フレーム周期で0と16を交互に繰り返す
        u = pyxel.frame_count  // 4 % 2 * 32
        print(u)
        if self.is_damaged:
            #ダメージ演出
            self.is_damaged = False
            for i in range(1, 15):
                pyxel.pal(i, 15)    #カラーパレットの色を置き換える
            pyxel.blt(self.x, self.y, 0, u, 144, 32, 16, 15)
            pyxel.pal() #カラーパレット元に戻す
        else:
            pyxel.blt(self.x, self.y, 0, u, 144, 32, 16, 15)

        # デバッグ用：センサーの範囲を薄い赤で表示
        width = self.hit_area[2] - self.hit_area[0]
        hight = self.hit_area[3] - self.hit_area[1]
        pyxel.rectb(self.x + self.hit_area[0], self.y + self.hit_area[1], width, hight, 8)
