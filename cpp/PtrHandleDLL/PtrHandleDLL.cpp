// =========================================================================
// PtrHandleDLL.cpp
//
// 目的:
//   C++側で確保したポインタ(アドレス)を Python(ctypes) に渡し、
//   Python はその値を「デリファレンスせずそのまま保持」して、
//   再び別の C++ 関数へ渡せることを確認するための最小サンプル。
//
//   画像処理・OpenCV・Media Foundation等は一切関係なく、
//   「ポインタの生成・受け渡し・破棄」だけを検証する。
// =========================================================================

#include <cstdio>

// -------------------------------------------------------------------------
// extern "C"
//   C++コンパイラは関数名を「名前修飾(name mangling)」して、
//   例えば CreateHandle は _Z12CreateHandlev のような別名になる。
//   extern "C" を付けることでC言語と同じ規則(修飾なし)にし、
//   Python の ctypes が "CreateHandle" という文字列のまま
//   GetProcAddress で関数を見つけられるようにする。
//
// __declspec(dllexport)
//   この関数をDLLの外部(実行ファイルや他言語)から呼び出せるように、
//   DLLのエクスポートテーブルに登録する。これが無いとDLL内部に
//   閉じた関数になり、ctypesからは "見えない" 状態になる。
//
// __stdcall
//   呼び出し規約(引数の渡し方・スタックの片付け方の約束事)の指定。
//   Win32 API と同じ規約にしておくと、Windows環境で挙動が安定する。
//   ただし __stdcall を付けると、32bit(x86)ビルドでは
//   エクスポート名が "_CreateHandle@0" のように装飾されてしまい、
//   Pythonから素の名前("CreateHandle")で呼べなくなる。
//   これを避けるため、本プロジェクトには PtrHandleDLL.def を追加し、
//   装飾なしの名前でエクスポートされるようにしている。
//   （x64ビルドでは呼び出し規約は事実上ひとつに統一されるため、
//     __stdcallを付けても名前の装飾は発生しない）
// -------------------------------------------------------------------------

// ■ CreateHandle
//   new で int を1つヒープに確保し、初期値 12345 を書き込んで
//   そのポインタ(アドレス)を返す。
extern "C" __declspec(dllexport) int* __stdcall CreateHandle()
{
    int* p = new int(12345);
    return p;
}

// ■ PrintValue
//   受け取ったポインタが nullptr ならエラー表示のみ行う。
//   nullptr でなければ、指している「値」と、ポインタ自体の「アドレス」の
//   両方を表示する。
extern "C" __declspec(dllexport) void __stdcall PrintValue(int* handle)
{
    if (handle == nullptr)
    {
        printf("[PrintValue] Error: handle is nullptr.\n");
        return;
    }

    printf("Address : %p\n", (void*)handle);
    printf("Value   : %d\n", *handle);
}

// ■ DestroyHandle
//   受け取ったポインタを delete して解放する。
//   nullptr の場合は何もしない。
extern "C" __declspec(dllexport) void __stdcall DestroyHandle(int* handle)
{
    if (handle == nullptr)
    {
        // 何もしない（delete nullptr 自体は安全だが、
        // 仕様上「何もしない」ことを明示するために早期returnする）
        return;
    }

    delete handle;
}
