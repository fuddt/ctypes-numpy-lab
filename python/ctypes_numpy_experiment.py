# -*- coding: utf-8 -*-
"""
ctypes と NumPy の理解を深めるための実験コード
================================================

このスクリプトの目的はただ一つ。

    「NumPy配列を書き換えると、取得したポインタが指しているメモリ内容も
     同時に変化する」

ことを実際に手を動かして確認することです。

NumPy配列は内部的に「連続したメモリ領域(バッファ)」を持っており、
Python側の array もポインタ側も、同じメモリを見ているだけです。
どちらから書き換えても、見ている先は同じメモリなので、当然もう片方にも
変化が反映されます。この「実体は1つ、見方が2通り」という感覚を
実験1〜4を通して体感します。

DLLは一切使用しません。ctypes は「メモリをポインタとして覗き見るための道具」
としてのみ使用します。

【実行方法】
    python ctypes_numpy_experiment.py

【Windows環境での注意】
    Windowsのコンソール(cmd.exe / PowerShell)は既定の文字コードが
    cp932(Shift-JIS系)になっていることが多く、このスクリプトのように
    日本語コメント・print文を含むUTF-8のファイルをそのまま実行すると
    日本語部分が文字化けすることがある。
    その場合は、実行前に文字コードをUTF-8に切り替えるか、
    Pythonの入出力エンコーディングをUTF-8に指定して実行する。

    - コマンドプロンプト / PowerShell の場合:
        chcp 65001
        python ctypes_numpy_experiment.py

    - PowerShellで環境変数だけ指定する場合:
        $env:PYTHONIOENCODING="utf-8"
        python ctypes_numpy_experiment.py

    - Git Bash などUnix系シェルの場合:
        PYTHONIOENCODING=utf-8 python ctypes_numpy_experiment.py
"""

import ctypes
import numpy as np


def hr(title):
    """見出しを区切り線付きで表示するだけの補助関数"""
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


# ============================================================
# 実験1: NumPy側を書き換えて、ポインタ側に反映されるか確認する
# ============================================================
hr("実験1: NumPy配列を書き換える → ポインタ経由で確認")

# uint8(符号なし8bit整数)の配列を作る。
# 1要素 = 1バイトなので、ctypes.c_ubyte(unsigned char)と相性が良い。
array1 = np.array([10, 20, 30, 40], dtype=np.uint8)
print("初期状態の NumPy配列:", array1)

# 配列の先頭アドレスを ctypes.POINTER(ctypes.c_ubyte) として取得する。
# array1.ctypes.data_as(...) は「このメモリ位置を、この型のポインタとして
# 見なして扱ってよい」というキャストを行うだけで、データのコピーは発生しない。
ptr1 = array1.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte))
print("取得したポインタ:", ptr1)
print("ポインタが指す先頭アドレス:", array1.ctypes.data)

# --- ここがポイント ---
# Python(NumPy)側から要素を書き換える。
# array1 のメモリバッファを直接いじる操作。
print()
print(">>> array1[1] = 99 を実行 <<<")
array1[1] = 99

print("書き換え後の NumPy配列   :", array1)

# ポインタ側から同じメモリを覗いてみる。
# NumPy側で書き換えたのに、ptr1 は一度も再取得していないことに注目。
# それでも同じメモリを指しているので、変化がそのまま見える。
print("ポインタ経由で覗いた値:")
print("  ptr1[0] =", ptr1[0])
print("  ptr1[1] =", ptr1[1])
print("  ptr1[2] =", ptr1[2])
print("  ptr1[3] =", ptr1[3])

# 一致確認
if list(array1) == [ptr1[0], ptr1[1], ptr1[2], ptr1[3]]:
    print("→ 一致! NumPy配列とポインタは同じメモリを指していることが確認できた。")
else:
    print("→ 不一致(ここに来たら何かおかしい)")


# ============================================================
# 実験2: 逆方向。ポインタ側を書き換えて、NumPy側に反映されるか確認する
# ============================================================
hr("実験2: ポインタ側を書き換える → NumPy配列に反映されるか確認")

print("書き換え前の NumPy配列:", array1)
print("書き換え前の ptr1[2]  :", ptr1[2])

# --- ここがポイント ---
# 今度は ctypes のポインタ経由でメモリに直接書き込む。
# NumPyの関数もメソッドも一切使っていない。
print()
print(">>> ptr1[2] = 200 を実行(ctypes経由の書き込み) <<<")
ptr1[2] = 200

print("書き換え後の NumPy配列:", array1)
print("→ NumPy側にも変化が反映されている。")
print("  実験1と2の結果から、NumPy配列とポインタは")
print("  「同じメモリを異なる方法で読み書きしているだけ」だと分かる。")


# ============================================================
# 実験3: 2次元画像(4x4, uint8)に +30 して clip する
# ============================================================
hr("実験3: 2次元配列(疑似画像)への演算と ctypes.data の確認")

# 4x4 の疑似画像データを作る。値は自由なので 0〜255 の適当な値にする。
img = np.array(
    [
        [0,   50,  100, 150],
        [200, 210, 220, 230],
        [240, 250, 255, 10],
        [20,  30,  40,  250],
    ],
    dtype=np.uint8,
)

print("補正前の画像データ:")
print(img)

# uint8 は 0〜255 しか表現できないため、単純に +30 すると
# 256 以上の値がオーバーフロー(ラップアラウンド)してしまう。
# 例: 250 + 30 = 280 → uint8だと 280 % 256 = 24 になってしまう。
# それを防ぐために、加算は一旦広い型(int)で行い、
# np.clip() で 0〜255 の範囲に収めてから uint8 に戻す。
corrected = np.clip(img.astype(np.int16) + 30, 0, 255).astype(np.uint8)

print()
print("補正後の画像データ(+30 して 0〜255 にクリップ):")
print(corrected)

# NumPy配列は .ctypes.data で「データ本体の先頭メモリアドレス」を
# 整数値として取得できる。これはポインタそのものではなく「アドレスの数値」。
print()
print("img.ctypes.data (画像データの先頭メモリアドレス) =", hex(img.ctypes.data))
print("corrected.ctypes.data (補正後データの先頭アドレス) =", hex(corrected.ctypes.data))
print("→ corrected は clip の結果として新しく作られた配列なので、")
print("  img とはアドレスが異なる(=別のメモリ領域)ことが分かる。")


# ============================================================
# 実験4: np.ascontiguousarray() の有無で flags / strides を比較する
# ============================================================
hr("実験4: 連続メモリ(C-contiguous)の重要性を確認する")

# まず「連続ではない配列」をわざと作る。
# 4x4 の配列からスライスで1つ飛ばしに取り出すと、
# 要素はメモリ上で飛び飛びになり、連続ではなくなる。
base = np.arange(16, dtype=np.uint8).reshape(4, 4)
print("元になる配列 base:")
print(base)

non_contig = base[:, ::2]  # 列を1つ飛ばしで取得 → メモリ上は連続しない
print()
print("非連続なスライス non_contig = base[:, ::2]:")
print(non_contig)

print()
print("--- ascontiguousarray() を使わない場合 ---")
print("non_contig.flags:")
print(non_contig.flags)
print("non_contig.strides:", non_contig.strides)

# np.ascontiguousarray() を使うと、必要であればメモリをコピーして
# 「先頭から隙間なく並んだ、C言語的に連続なメモリレイアウト」を作ってくれる。
contig = np.ascontiguousarray(non_contig)

print()
print("--- ascontiguousarray() を使った場合 ---")
print("contig.flags:")
print(contig.flags)
print("contig.strides:", contig.strides)

print()
print("non_contig.ctypes.data =", hex(non_contig.ctypes.data))
print("contig.ctypes.data     =", hex(contig.ctypes.data))
print("→ ascontiguousarray() によって新しいメモリ領域にコピーされたため、")
print("  アドレスが変わっている(non_contig とは別物になった)。")

# --- なぜDLL(外部のCコード等)に渡す場合に連続メモリが重要なのか ---
#
# 1. ポインタは「先頭アドレス」しか渡せない。
#    DLL側(C言語のコード)は、渡された先頭アドレスから
#    「型のサイズ分だけ隙間なく並んでいる」ことを前提に
#    ptr[0], ptr[1], ptr[2] ... と読み進める。
#
# 2. しかし non_contig のように strides が「詰まっていない」配列は、
#    要素と要素の間にメモリ上の隙間(スキップされた元データ)がある。
#    NumPyはその隙間を意識して正しく読み書きできるが、
#    DLL側はNumPyのstrides情報を知らないただのポインタしか受け取らないため、
#    隙間を考慮できず、誤った値を読み書きしてしまう(結果が壊れる)。
#
# 3. だからこそ、DLL(外部関数)にポインタを渡す前には
#    np.ascontiguousarray() で「隙間のない連続メモリ」に変換し、
#    「ポインタ + サイズ」だけの情報でも正しく解釈できる状態にしておく
#    必要がある。


# ============================================================
# まとめ
# ============================================================
hr("まとめ")
print("""
実験1・2から分かったこと:
  NumPy配列とctypesのポインタは、それぞれ別の「入り口」に見えるが、
  実体は同じメモリ領域を指している。どちらから書き込んでも、
  もう片方から見た結果は必ず一致する。
  → 「コピーではなく、同じメモリの共有」であることが確認できた。

実験3から分かったこと:
  NumPyの演算(+30 や np.clip)は、多くの場合「新しい配列」を
  メモリ上に作り出す。演算前後でctypes.dataのアドレスが変わるのは、
  演算結果が元のメモリを上書きしたのではなく、別の場所に
  新しいメモリが確保されたことを意味する。
  （array1[1]=99 のような「要素への直接代入」は新しい配列を作らず、
    既存メモリを書き換える点が実験1・2との違い。)

実験4から分かったこと:
  NumPy配列は「先頭ポインタ」だけでなく、strides(要素間の距離)という
  情報を使って柔軟にメモリを解釈している。
  一方、DLLなど外部のCコードはポインタとサイズしか受け取れず、
  strides情報を認識できないため、メモリが連続していることを
  前提に動作する。
  非連続な配列をそのままポインタとして渡すと、
  DLL側は隙間を無視して詰めて読んでしまい、データが壊れる。
  そのため np.ascontiguousarray() で連続メモリに変換してから
  ポインタを渡す必要がある。
""")
