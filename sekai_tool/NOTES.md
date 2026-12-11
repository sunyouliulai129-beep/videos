# せかいの食卓 制作メモ

チャンネル: YouTube「せかいの食卓」@sekai_shokutaku (channel id UCKmfjIYCkS3ByqTBCxGZoqQ、旧ゼロから共和国)
公開済み: No.01 タイ（フォークは押す係）/ No.02 アメリカ（チップ）/ No.03 イタリア（パスタは切らない）

## 作り方
- 縦1080x1920 30fps。gen.py（部品）→ countries.py（国ごとの場面・カード・C辞書）→ anim2.py build3（手の動き・効果音・字幕を声に合わせて書き出し）
- 声: ユーザーのPCのVOICEVOX（127.0.0.1:50021）。ナレ=春日部つむぎ(8)、現地の人=国ごとに別キャラ(14/11/13…)。
  PCで ダウンロード\youtube\sekai\声をつくる.bat（make_voice.ps1）を実行 → voice\*.wav を device_stage_files で取り込む
- 言葉と映像は全部一致させる（ユーザーの強い要望）：言った瞬間に手が動く・音が鳴る・カードの絵もナレと一致。食べていないのに噛む音などは入れない
- AI感をなくす（手描き風の線のゆらぎ、ASMR風の効果音）
- 保存: PCの C:\Users\syuns\Downloads\youtube\sekai に「せかいの食卓NN_国名.mp4」

## アップ
- GitHub videos に mp4 を git push → YouTube Studio（アプリ内ブラウザ）で raw.githubusercontent.com の動画を fetch → input[type=file] に DataTransfer で入れてアップ
- 最後の「公開」は必ず本物のクリックで（JSのclickだと下書きのまま残った）。公開後に一覧で Public か確認
- Windsor(youtube, account 117668)の upload_video も同チャンネルだが無料プランは1日1本

## 改善メモ（2026-12-11 調査）
- 最初の1〜2秒が勝負 → 1秒目に「それ、NG！」場面＋ブザーを先に見せてから巻き戻す
- 長さ25秒前後（カード3枚→2枚）
- 最後のコマを最初につなげてループ再生を狙う
- タイトルは「〇〇で△△したら怒られた」形式を継続、数字を見て比較

## 収益化ポリシーに引っかからないために
- 毎回ちがう国・ちがうマナー・ちがう場面と絵、ナレ台本も毎回新しく書く（使い回し・量産テンプレ感を避ける）
- 事実は毎回Web検索で確認し、言い過ぎない（「〜とされがち」）
- 他人の動画・キャラ・ロゴ・音楽は使わない。BGMと効果音は自作
- 1日1本まで
