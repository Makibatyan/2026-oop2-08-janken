from flask import Flask, request, render_template
import random # ランダムデータ作成のためのライブラリ
from datetime import datetime

app = Flask(__name__)

# 1. プロジェクトのトップ（じゃんけんアプリや、課題のアプリへのリンクを配置するだけ）
@app.route('/')
def index():
    return render_template('index.html')


# 2. じゃんけんアプリの入力フォーム
@app.route('/janken')
def janken():
    # じゃんけんの入力画面のテンプレートを呼び出し
    return render_template('janken_form.html')


# 3. じゃんけんデータ送信先とじゃんけん結果表示画面
@app.route('/janken/play', methods=["POST"])
def janken_play():

    # <input type="text" id="your_name" name="name">
    name = request.form.get("name")
    if not name:
        name = "名無しさん"
    
    # <input type="radio" id="hand_rock" value="rock" name="hand">
    # <input type="radio" id="hand_scissor" value="scissor" name="hand">
    # <input type="radio" id="hand_paper" value="paper" name="hand">
    hand = request.form.get("hand", None)

    # ▼ 追加：接待モードのチェック状態を取得（チェックありなら "on"、なしなら None）
    settai = request.form.get("settai", None)

    # ▼ 変更：接待モードか通常モードかでCPUの手を決める
    if settai is not None:
        # 接待モードON：手が未選択(None)の場合はグー("rock")にする
        if hand is None:
            hand = "rock"
        
        # プレイヤーに必ず負ける手をCPUに設定
        if hand == "rock":
            cpu = "scissor"
        elif hand == "scissor":
            cpu = "paper"
        elif hand == "paper":
            cpu = "rock"
    else:
        # 接待モードOFF：リストの中からランダムに選ぶ
        cpu = random.choice(["rock", "scissor", "paper"])

    # 勝利判定用のフラグ（初期値はFalse）
    is_win = False

    # じゃんけん処理
    if hand == cpu:
        result_message = "あいこ"
    else:
        if hand == "rock":
            if cpu == "scissor":
                result_message = "{}の勝ち".format(name)
                is_win = True  # 勝利時はTrue
            else:
                result_message = "{}の負け".format(name)
        elif hand == "scissor":
            if cpu == "paper":
                result_message = "{}の勝ち".format(name)
                is_win = True  # 勝利時はTrue
            else:
                result_message = "{}の負け".format(name)
        elif hand == "paper":
            if cpu == "rock":
                result_message = "{}の勝ち".format(name)
                is_win = True  # 勝利時はTrue
            else:
                result_message = "{}の負け".format(name)
        else:
            result_message = "後出しはダメです。"

    # 渡したいデータを先に定義しておいてもいいし、テンプレートを先に作っておいても良い
    return render_template('janken_play.html',
                           result_message=result_message,
                           name=name,
                           hand=hand,
                           cpu=cpu,
                           is_win=is_win
                           )

# 4. 占いアプリの入力フォーム
@app.route('/uranai')
def uranai():
    return render_template('uranai_form.html')


# 5. 占い結果表示画面（仮実装）
@app.route('/uranai/play', methods=["POST"])
def uranai_play():
    name = request.form.get("name", "").strip()
    birthday_str = request.form.get("birthday", "").strip()

    # 5段階のメッセージ定義
    messages = {
        5: "最高の一日になりそう！思い切った行動が吉を呼びます。",
        4: "とても良い運気です。周りの人との協力が成功のカギ。",
        3: "穏やかで安定した一日。焦らずマイペースに進みましょう。",
        2: "少し慎重さが求められる日。忘れ物や確認ミスに注意。",
        1: "無理は禁物の一日。ゆっくり休んでエネルギーを蓄えましょう。"
    }

    # バリデーション（名前未入力、生年月日未入力、日付変換エラー）
    is_valid = True
    birth_int = 0

    if not name or not birthday_str:
        is_valid = False
    else:
        try:
            birth_date = datetime.strptime(birthday_str, "%Y-%m-%d")
            birth_int = int(birth_date.strftime("%Y%m%d"))
        except ValueError:
            is_valid = False

    if not is_valid:
        rank = 1
        message = "入力不備で占えませんでした"
        display_name = name if name else "ゲスト"
    else:
        today_int = int(datetime.now().strftime("%Y%m%d"))
        results_table = [5, 1, 3, 2, 4]
        
        diff = abs(today_int - birth_int)
        index = (diff * len(name)) % 5
        rank = results_table[index]
        message = messages[rank]
        display_name = name

    return render_template(
        'uranai_play.html',
        name=display_name,
        rank=rank,
        message=message
    )
if __name__ == '__main__':
    # portは適宜書き換えてください
    app.run(host="127.0.0.1", port=8888, debug=True)