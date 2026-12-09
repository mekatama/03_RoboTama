import pyxel
from collision import in_collision, push_back
from .enemy_bullet import Enemy_Bullet  # enemyのBulletクラス 
from .particle import Particle          # 破壊時particle
from .item import Item                  # item

# 敵クラス(固定敵_攻撃なし)
class E_Boss_2:
    #定数
    ARMER = 50
    WALK_SPEED = 0.1
    MOVE_RIGHT = 1376       # 移動右端(176マス目 * 8ドット - 4マス目(boss幅) * 8ドット)
    MOVE_LEFT = 1280        # 移動左端(160マス目 * 8ドット)
    MODE1_2 = 0             # 【基本3、開発中1】mode1 → mode2
    MODE3_4 = 0             # 【基本3、開発中1】mode3 → mode4
    FIRE1 = 10              # 攻撃A間隔前半
    FIRE1_IN_COOLTIME = 5   # 攻撃A停止判定の弾数
    FIRE1_COOLTIME = 60     # 攻撃A全体クールタイム
    MODE2_DASH_MAE = 60     # dash予兆
    MODE2_DASH_COOLTIME = 60# dash後のクールタイム
    MODE3_SHOT_MAE = 60     # shot予兆
    FIRE2 = 20              # 攻撃B間隔前半
    FIRE2_IN_COOLTIME = 10  # 攻撃B停止判定の弾数
    FIRE2_COOLTIME = 60     # 攻撃B全体クールタイム
    FIRE3 = 60              # 攻撃C間隔前半
    FIRE3_IN_COOLTIME = 5   # 攻撃B停止判定の弾数
    FIRE3_COOLTIME = 30     # 攻撃B全体クールタイム

    enemy_bullets = []  # 敵の弾のリスト

    # 敵を初期化してゲームに登録する
    def __init__(self, game, x, y, type, dir):
        self.game = game
        self.x = x
        self.y = y - 16                 # 初期位置を画面外へ
        self.dx = 0
        self.dy = 0
        self.type = type
        self.dir = dir    
        self.armor = E_Boss_2.ARMER     # 装甲
        self.count = 0                  # 制御用カウント
        self.countBullet = 0            # 弾数カウント
        self.countCooltime = 0          # クールタイムカウント
        self.countMode = 0              # mode切り替え用カウント
        self.isDash = False             # dash flag
        self.flyMode = 0                # 浮遊制御 0:通常 1:上昇 2:浮遊 3:BOSS2演出用

        self.fire_timer = 0             # 攻撃タイマー
        self.suki_timer = 0             # 攻撃の隙タイマー
        self.countShot = 4              # 弾数のカウント
        self.mode = 0                   # 行動切り替え用 
        self.countDeadDemo = 0          # 撃破演出制御カウント
        self.isStart = False            # 
        self.isAtk = False              # 
        self.is_damaged = False         # ダメージを受けたかどうか
        self.isRise = False             # 上昇中flag
        self.isMode4End = False         # mode4終了flag
#        self.isBossDead = False             # 撃破演出起動flag
        self.hit_area = (0, -8, 16, 8)  # 当たり判定の領域 (x1,y1,x2,y2) 

    # 敵にダメージを与える
    def add_damage(self, power):
        self.armor -= power
        if self.armor <= 0:  # 
            """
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
            """
            # 撃破演出起動(gamepyのflag)
            self.game.isBoss2Demo = True

            # BOSS2死亡flag立てる
#            if self.game.isBoss2Kill == False:
#                self.game.isBoss2Kill = True
            # 敵をリストから削除する
#            if self in self.game.enemies:  # 敵リストに登録されている時
#                self.game.enemies.remove(self)
            # スコアを加算する
    #        self.game.score += self.level * 10
        else:
            self.is_damaged = True
            # ダメージ音を再生する
#            pyxel.play(2, 1, resume=True)   # チャンネル2で割り込み再生させる
            return                          # 処理終了
    # 敵を更新する
    def update(self):
        # 0.着地して待機
        if self.mode == 0:
            self.count += 1
            if self.count == 60:
                self.count = 0
                self.countBullet = E_Boss_2.FIRE1_IN_COOLTIME
                self.countCooltime = E_Boss_2.FIRE1_COOLTIME
                self.countMode = E_Boss_2.MODE1_2
                self.mode = 1
                print("to mode1")
        # 1.弾A攻撃(しゃがみ回避可能)
        elif self.mode == 1:
            if self.countBullet > 0:
                if self.count > 0:
                    self.count -= 1
                else:  # 弾を発射する
                    self.game.enemy_bullets.append(
                        Enemy_Bullet(self.game, self.x - 4, self.y - 4, 1, 0, self.dir, 0)
                    )
                    self.count = E_Boss_2.FIRE1
                    self.countBullet -= 1
            else:
                if self.countCooltime > 0:      # cooltime中
                    self.countCooltime -= 1
                else:                           # cooltime終了
                    self.countBullet = E_Boss_2.FIRE1_IN_COOLTIME
                    self.countCooltime = E_Boss_2.FIRE1_COOLTIME
                    if self.countMode > 0:
                        self.countMode -= 1
                    else:                       # mode判定
#                        self.countMode = 3
                        self.count = E_Boss_2.MODE2_DASH_MAE
                        self.mode = 2
                        print("to mode2")
        # 2.溜め→体当たりダッシュ(しゃがみ回避不可)→方向転換
        elif self.mode == 2:
            if self.count > 0:
                self.count -= 1
                # エフェクトを生成する
                self.game.particles.append(
                    Particle(self.game, self.x + 16, self.y + 8, -1, 2)
                )
            else:  # dashする
                if self.x > 1296:
                    self.dx = -1.5
                # 停止して振り向く
                else:
                    self.dx = 0
                    self.dir = 1
                    if self.y > 80:
                        self.flyMode = 1
                    else:
                        self.flyMode = 2
                        self.count = E_Boss_2.MODE3_SHOT_MAE
                        self.countBullet = E_Boss_2.FIRE2_IN_COOLTIME
                        self.countCooltime = E_Boss_2.FIRE2_COOLTIME
                        self.countMode = E_Boss_2.MODE3_4
                        self.mode = 3
                        print("to mode3")
        # 3.[浮遊]弾B放物線攻撃(ランダム要素入れたい)
        elif self.mode == 3:
            if self.countBullet > 0:
                if self.count > 0:
                    self.count -= 1
                else:  # 弾B放物線攻撃する
                    self.game.enemy_bullets.append(
                        Enemy_Bullet(self.game, self.x - 1, self.y - 8, pyxel.rndf(0.2, 1.5), -3.5, self.dir, 5)
                    )
                    self.count = E_Boss_2.FIRE2
                    self.countBullet -= 1
            else:
                if self.countCooltime > 0:      # cooltime中
                    self.countCooltime -= 1
                else:                           # cooltime終了
                    self.countBullet = E_Boss_2.FIRE2_IN_COOLTIME
                    self.countCooltime = E_Boss_2.FIRE2_COOLTIME
                    if self.countMode > 0:
                        self.countMode -= 1
                    else:                       # mode判定
                        self.flyMode = 2
#                        self.countMode = 3
#                        self.count = E_Boss_2.MODE2_DASH_MAE
                        self.countBullet = E_Boss_2.FIRE3_IN_COOLTIME
                        self.countCooltime = E_Boss_2.FIRE3_COOLTIME
                        self.mode = 4
                        print("to mode4")
        # 4.上昇→空中浮遊でplayerの頭上ホーミングしつつ下に攻撃
        elif self.mode == 4:
            if self.y > 40:
                self.flyMode = 1
            else:
                self.flyMode = 2
                # 1. プレイヤーのX座標に時間差で追従
                # 係数を小さくするほど、より遅れてゆっくり追従します
                if self.isMode4End == False:
                    target_x = self.game.player.x
                    self.x += (target_x - self.x) * 0.05
                # 
                if self.countBullet > 0:
                    if self.count > 0:
                        self.count -= 1
                    else:  # 弾を発射する
                        self.game.enemy_bullets.append(
                            Enemy_Bullet(self.game, self.x + 4, self.y + 1, 0, 4, self.dir, 4)
                        )
                        self.count = E_Boss_2.FIRE3
                        self.countBullet -= 1
                else:
                    self.isMode4End = True
                    if self.x <= 1376:
                        self.dx = 0.5
                        print(self.x)
                    else:
                        self.count = 0
                        self.dx = 0
                        self.dir = -1
                        self.flyMode = 0
                        self.mode = 0
                        print("to mode0")


        # 撃破演出
        if self.game.isBoss2Demo ==True:
            self.mode = 5
            self.countDeadDemo += 1
            self.flyMode = 3                    # 演出mode扱いにする
            if 1 <= self.countDeadDemo <= 25:   # 
                if self.countDeadDemo % 5 == 1: # 5count毎に分岐
                    # 1, 6, 11, 16, 21フレーム目：ランダム移動
                    self.dx = pyxel.rndf(-1.5, 1.5)
                    self.dy = pyxel.rndf(-1.5, 1.5)
                    # 爆発エフェクトを生成する
                    self.game.particles.append(
                        Particle(self.game, self.x + 8, self.y + 4, 0, 6)
                    )
                    # 爆発(ランダム)エフェクトを生成する
                    for i in range(4):
                        self.game.particles.append(
                            Particle(self.game, self.x + 8, self.y + 4, 0, 7)
                        )
                    # 破片
                    num_particles = pyxel.rndi(3, 6) # 飛び散る数をランダムに
                    for i in range(num_particles):
                        self.game.particles.append(
                            Particle(self.game, self.x + 8, self.y + 4, 1, 9)
                        )
                    num_particles = pyxel.rndi(3, 6) # 飛び散る数をランダムに
                    for i in range(num_particles):
                        self.game.particles.append(
                            Particle(self.game, self.x + 8, self.y + 4, -1, 9)
                        )
                elif self.countDeadDemo % 5 == 0:
                    # 5, 10, 15, 20, 25フレーム目：停止
                    self.dx = 0
                    self.dy = 0             
            if 26 <= self.countDeadDemo <= 50:   # 
                if self.countDeadDemo % 3 == 1: # 3count毎に分岐
                    # 爆発エフェクトを生成する
                    self.game.particles.append(
                        Particle(self.game, self.x + 8, self.y, 0, 6)
                    )
                    # 爆発(ランダム)エフェクトを生成する
                    for i in range(4):
                        self.game.particles.append(
                            Particle(self.game, self.x + 8, self.y, 0, 7)
                        )
                    # 破片
                    num_particles = pyxel.rndi(3, 6) # 飛び散る数をランダムに
                    for i in range(num_particles):
                        self.game.particles.append(
                            Particle(self.game, self.x + 8, self.y, 1, 9)
                        )
                    num_particles = pyxel.rndi(3, 6) # 飛び散る数をランダムに
                    for i in range(num_particles):
                        self.game.particles.append(
                            Particle(self.game, self.x + 8, self.y, -1, 9)
                        )
            if self.countDeadDemo == 51:   #
                # エフェクト生成
                self.game.particles.append(
                    Particle(self.game, self.x + 8, self.y, 0, 12)
                )
            if self.countDeadDemo == 55:   #
                # 敵をリストから削除する
                if self in self.game.enemies:  # 敵リストに登録されている時
                    self.game.enemies.remove(self)
                # BOSS2死亡flag立てる
                if self.game.isBoss2Kill == False:
                    self.game.isBoss2Kill = True


        # 移動単位
        if self.flyMode == 0:
            self.dy = min(self.dy + 1, 3)   # 通常
        elif self.flyMode == 1:
            self.dy = -1                    # 上昇
        elif self.flyMode == 2:
            self.dy = 0                     # 浮遊
        else:
            pass

        # 押し戻し処理
        self.x, self.y = push_back(self.x, self.y, self.dx, self.dy, self.isRise)
        # 移動
        self.x += self.dx
        # Y方向の移動はpush_backで制御している

    # 敵を描画する
    def draw(self):
        # 4フレーム周期で0と16を交互に繰り返す
        u = pyxel.frame_count  // 4 % 2 * 16
        if self.is_damaged:
            #ダメージ演出
            self.is_damaged = False
            for i in range(1, 15):
                pyxel.pal(i, 15)    #カラーパレットの色を置き換える
            if self.mode == 0 or self.mode == 1:
                pyxel.blt(self.x, self.y - 8, 0, 32 + u, 56, 16 * self.dir, 16, 0)
            if self.mode == 2:
                pyxel.blt(self.x, self.y - 8, 0, 0, 72, 16 * self.dir, 16, 0)
            if self.mode == 3:
                pyxel.blt(self.x, self.y - 8, 0, 32 + u, 72, 16 * self.dir, 16, 0)
            if self.mode == 4:
                pyxel.blt(self.x, self.y - 8, 0, 32 + u, 88, 16 * self.dir, 16, 0)
#            pyxel.blt(self.x, self.y - 8, 0, 32 + u, 56, 16 * self.dir, 16, 0)
            pyxel.pal() #カラーパレット元に戻す
        else:
            if self.mode == 0 or self.mode == 1:
                pyxel.blt(self.x, self.y - 8, 0, 32 + u, 56, 16 * self.dir, 16, 0)
            if self.mode == 2:
                pyxel.blt(self.x, self.y - 8, 0, 0, 72, 16 * self.dir, 16, 0)
            if self.mode == 3:
                pyxel.blt(self.x, self.y - 8, 0, 32 + u, 72, 16 * self.dir, 16, 0)
            if self.mode == 4:
                pyxel.blt(self.x, self.y - 8, 0, 32 + u, 88, 16 * self.dir, 16, 0)

        """
        # デバッグ用：センサーの範囲を薄い赤で表示
        width = self.hit_area[2] - self.hit_area[0]
        hight = self.hit_area[3] - self.hit_area[1]
        pyxel.rectb(self.x + self.hit_area[0], self.y + self.hit_area[1], width, hight, 8)
        """