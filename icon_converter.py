import tkinter as tk
from tkinter import filedialog, messagebox
import os
from PIL import Image, ImageTk, ImageDraw, ImageEnhance, ImageFilter
from icon_config import ICON_OPTIMIZE
import ctypes
import tempfile
import shutil
from writers.icon_writer import IconWriter

def validate_icon(icon_path):
    """Windows APIでICOが読み込めるか確認"""
    IMAGE_ICON = 1
    LR_LOADFROMFILE = 0x10

    hicon = ctypes.windll.user32.LoadImageW(
        None,
        icon_path,
        IMAGE_ICON,
        0,
        0,
        LR_LOADFROMFILE,
    )

    if hicon:
        ctypes.windll.user32.DestroyIcon(hicon)
        return True

    return False


def show_preview(img):
    """各サイズを一覧表示"""

    preview = tk.Toplevel()
    preview.title("アイコンプレビュー")

    temp_dir = tempfile.mkdtemp(prefix="icon_preview_")

    sizes = [16, 32, 48, 64, 128, 256]

    preview.photos = []

    for index, size in enumerate(sizes):

        resized = create_icon_image(img, size, ICON_OPTIMIZE)
        # resized = img.copy()
        # resized.thumbnail((size, size), Image.LANCZOS)

        # 背景サイズ（最低64×64）
        canvas_size = max(size, 64)

        # 市松模様背景を作成
        checker = create_checkerboard(canvas_size, canvas_size)

        # RGBAへ変換（透明保持）
        # resized = resized.convert("RGBA")

        # 中央へ貼り付け
        x = (canvas_size - resized.width) // 2
        y = (canvas_size - resized.height) // 2

        checker.paste(resized, (x, y), resized)


        photo = ImageTk.PhotoImage(checker)     
        preview.photos.append(photo)

        frame = tk.Frame(preview, padx=10, pady=10)
        frame.grid(row=index // 3, column=index % 3)

        tk.Label(frame, text=f"{size} x {size}").pack()

        image_label = tk.Label(
            frame,
            image=photo,
            width=max(size, 64),
            height=max(size, 64),
            relief="solid",
            bd=1,
            bg="white",
        )
        image_label.image = photo
        image_label.pack()


    def close():
        shutil.rmtree(temp_dir, ignore_errors=True)
        preview.destroy()

    preview.protocol("WM_DELETE_WINDOW", close)

def create_icon_image(
    img: Image.Image,
    size: int,
    optimize
) -> Image.Image:
    """
    指定サイズのアイコン画像を生成する。

    ・RGBA化（透明保持）
    ・正方形キャンバスへ中央配置
    ・Lanczosで高品質縮小
    """

    # RGBA化
    img = img.convert("RGBA")

    # 元画像サイズ
    w, h = img.size

    # 正方形キャンバス作成（透明）
    side = max(w, h)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))

    # 中央配置
    x = (side - w) // 2
    y = (side - h) // 2
    square.paste(img, (x, y), img)

    # 指定サイズへ縮小
    # return square.resize((size, size), Image.LANCZOS)
    icon = square.resize(
        (size, size),
        Image.LANCZOS,
    )

    config = optimize.get(size)

    if config is None:
        return icon

    if config.sharpness is not None:
        icon = ImageEnhance.Sharpness(icon).enhance(
            config.sharpness
        )

    if config.unsharp_radius is not None:

        icon = icon.filter(
            ImageFilter.UnsharpMask(
                radius=config.unsharp_radius,
                percent=config.unsharp_percent,
                threshold=config.unsharp_threshold,
            )
        )

    return icon

def create_checkerboard(width, height, cell_size=8):
    """市松模様の背景画像を作成"""
    bg = Image.new("RGBA", (width, height), (255, 255, 255, 255))
    draw = ImageDraw.Draw(bg)

    color1 = (255, 255, 255, 255)
    color2 = (220, 220, 220, 255)

    for y in range(0, height, cell_size):
        for x in range(0, width, cell_size):
            if ((x // cell_size) + (y // cell_size)) % 2:
                draw.rectangle(
                    [x, y, x + cell_size - 1, y + cell_size - 1],
                    fill=color2,
                )

    return bg


def convert_image_to_icon():
    """Convert selected image to icon and save in the same folder."""
    # 1. 対象画像ファイルを選択
    img_path = filedialog.askopenfilename(
        title="対象の画像ファイルを選択",
        filetypes=[
            ("画像ファイル", "*.png *.jpg *.jpeg *.bmp *.gif"),
            ("すべてのファイル", "*.*"),
        ],
    )

    if not img_path:
        return  # キャンセルされた場合は何もしない

    # 保存先を同フォルダに設定 (デフォルトの場所が現在のディレクトリ)
    save_dir = filedialog.askdirectory(
        title="アイコンを保存するフォルダを選択",
        initialdir=img_path.rsplit("\\", 1)[0],
    )

    if not save_dir:
        messagebox.showwarning("警告", "保存先のフォルダを選択してください。")
        return

    # 2. 画像ファイルを読み込み、アイコンに変換する
    try:
        img = Image.open(img_path)
        print(f"画像ファイルを読み込みました: {img_path}")

        # 複数のアイコンサイズ (16, 32, 48, 64, 128, 256px)
        icon_sizes = [16, 32, 48, 64, 128, 256]
        print(f"アイコンサイズ: {icon_sizes}")

        # 3. アイコンとして保存 (同フォルダに保存)
        base_name = os.path.splitext(os.path.basename(img_path))[0]
        icon_filename = os.path.join(save_dir, f"{base_name}.ico")        
        print(f"アイコンを保存: {icon_filename}")

        images = {}
        for size in icon_sizes:
            images[size] = create_icon_image(img, size, ICON_OPTIMIZE)

        IconWriter().save(
            images,
            icon_filename,
        )
        # icon = create_icon_image(img, 256)
        # Pillow の ICO フォーマットでは、sizes パラメータに (W, H) タプルのリストを渡す
        # sizes_param = [(s, s) for s in icon_sizes]
        # icon.save(
        #     icon_filename,
        #     format="ICO",
        #     sizes=sizes_param
        # )

        print(f"ファイルサイズ: {os.path.getsize(icon_filename)} bytes")
        print("変換完了!")
        ok = validate_icon(icon_filename)

        messagebox.showinfo(
            "変換完了",
            f"""画像がアイコンへ変換されました。

        Windows読込 : {"成功" if ok else "失敗"}

        ファイルサイズ
        {os.path.getsize(icon_filename):,} bytes

        保存先
        {icon_filename}
        """
        )

        show_preview(img)


    except Exception as e:
        print(f"エラーが発生しました: {e}")
        messagebox.showerror("エラー", f"変換中にエラーが発生しました。: {e}")


def main():
    """メインウィンドウを作成して実行する."""
    root = tk.Tk()
    root.title("画像アイコン変換ツール")
    root.geometry("500x250")

    # ラベル
    label_text = "1. 対象の画像ファイルを選択して、[変換] ボタンを押してください。\n\n" \
                 "選択した画像が同じフォルダに.ico ファイルとして保存されます。"

    label = tk.Label(
        root,
        text=label_text,
        wraplength=480,
        justify="left",
        font=("MS PGothic", 12),
    )
    label.pack(padx=20, pady=(20, 10))

    # 変換ボタン
    convert_btn = tk.Button(
        root,
        text="[ アイコンに変換 ]",
        command=lambda: convert_image_to_icon(),
        font=("MS PGothic", 14),
        width=30,
        height=2,
    )
    convert_btn.pack(padx=20, pady=(5, 40))

    # ボタンスタイル設定
    # style = tk.Style()
    # style.configure("TButton", font=("MS PGothic", 12), padding=8)

    root.mainloop()


if __name__ == "__main__":
    main()
