# ctypes-numpy-lab

Python の `ctypes` と `NumPy`、そして C++ の DLL の間で「ポインタ(メモリアドレス)」がどう受け渡され、どう共有されるのかを手を動かして理解するための学習用実験リポジトリです。

DLLは実際にビルドして使う実験（`cpp/`）と、DLLを一切使わずNumPyとctypesだけで完結する実験（`python/ctypes_numpy_experiment.py`）の両方を含みます。

## ディレクトリ構成

```
src/
├── cpp/
│   └── PtrHandleDLL/          Visual Studio (MSBuild) で作る学習用DLL
│       ├── PtrHandleDLL.sln
│       ├── PtrHandleDLL.vcxproj
│       ├── PtrHandleDLL.cpp
│       └── PtrHandleDLL.def
└── python/
    ├── ctypes_numpy_experiment.py   DLLなし。NumPy配列とctypesポインタの実験
    └── test_handle.py               DLLあり。C++が発行したポインタの受け渡し実験
```

## `python/ctypes_numpy_experiment.py`

DLLを一切使わず、次のことを確認する実験です。

> NumPy配列を書き換えると、ctypesで取得したポインタが指しているメモリ内容も同時に変化する（逆方向も同様）

NumPy配列とctypesのポインタは、どちらも「同じメモリ領域」を異なる方法で覗いているだけであり、コピーではないことを、以下の4つの実験を通して確認します。

1. **実験1**: `uint8`配列を作り、`ctypes.POINTER(ctypes.c_ubyte)`としてポインタを取得。Python(NumPy)側で要素を書き換え、ポインタ経由で覗いても同じ値になることを確認する。
2. **実験2**: 逆方向。ポインタ側からメモリを書き換え、NumPy配列にも反映されることを確認する。
3. **実験3**: 4x4のuint8「疑似画像」に対して `+30` して `np.clip` で0〜255に収める演算を行い、演算前後で `img.ctypes.data`（先頭アドレス）がどう変わるかを確認する。
4. **実験4**: `np.ascontiguousarray()` の有無で `flags` / `strides` がどう変わるかを比較し、DLLなど外部のC言語コードにポインタを渡す際に「メモリが連続していること」がなぜ重要なのかをコード内コメントで解説する。

### 実行方法

```
python python/ctypes_numpy_experiment.py
```

Windows環境では、コンソールの既定の文字コード(cp932)により日本語のprint出力が文字化けすることがあります。その場合は以下のいずれかで実行してください。

```
# コマンドプロンプト / PowerShell
chcp 65001
python python/ctypes_numpy_experiment.py

# PowerShellで環境変数のみ指定する場合
$env:PYTHONIOENCODING="utf-8"
python python/ctypes_numpy_experiment.py

# Git Bash などUnix系シェル
PYTHONIOENCODING=utf-8 python python/ctypes_numpy_experiment.py
```

## `cpp/PtrHandleDLL` と `python/test_handle.py`

こちらはDLLを実際に使う実験です。C++側の `PtrHandleDLL.cpp` が3つの関数をエクスポートします。

- `CreateHandle()` : `int` を1つヒープに確保し、そのポインタ(アドレス)を返す
- `PrintValue(handle)` : 渡されたポインタが指す値とアドレスを表示する
- `DestroyHandle(handle)` : 渡されたポインタを解放する

`python/test_handle.py` は、この3つの関数を `ctypes.WinDLL` 経由で呼び出し、C++が発行したポインタ(アドレス)を Python 側は中身を読み書きすることなく「そのまま右から左へ受け渡すだけ」で成立することを確認します。あわせて、`__stdcall` 呼び出し規約の注意点や、`restype` / `argtypes` を設定する必要性についてもコード内コメントで解説しています。

### ビルド方法

Visual Studio で `cpp/PtrHandleDLL/PtrHandleDLL.sln` を開き、`x64 / Debug` 構成でビルドしてください。生成された `PtrHandleDLL.dll` のパスは `test_handle.py` 内の `DLL_PATH` の指定と合わせる必要があります(ビルド構成を変えた場合はパスの修正が必要です)。

## ライセンス

[MIT License](./LICENSE)
