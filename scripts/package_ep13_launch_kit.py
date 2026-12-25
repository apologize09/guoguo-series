import os
import shutil
import subprocess
import zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

DELIV_ROOT = "/workspace/deliverables"
SRC_DIR = os.path.join(DELIV_ROOT, "ep13_father_love_16x9")
KIT_DIR = os.path.join(DELIV_ROOT, "guoguo_ep13")
ZIP_PATH = os.path.join(DELIV_ROOT, "和果果长大的日子_EP13_抖音微信双平台首发物料包.zip")
WORK_DIR = "/workspace/ep13_kit_work"
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
AVATAR_SRC = os.path.join(DELIV_ROOT, "guoguo_ep12", "账号官方头像_1x1_抖音微信通用.png")

os.makedirs(KIT_DIR, exist_ok=True)
os.makedirs(WORK_DIR, exist_ok=True)


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r


def extract_frame(video_path, ts, out_png):
    run(["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", video_path, "-frames:v", "1", "-q:v", "1", out_png])


def crop_to_aspect(img, tw, th, focus_x=0.5, focus_y=0.45):
    w, h = img.size
    tr = tw / th
    cr = w / h
    if cr > tr:
        nw = int(h * tr)
        left = int((w - nw) * focus_x)
        left = max(0, min(w - nw, left))
        box = (left, 0, left + nw, h)
    else:
        nh = int(w / tr)
        top = int((h - nh) * focus_y)
        top = max(0, min(h - nh, top))
        box = (0, top, w, top + nh)
    out = img.crop(box).resize((tw, th), Image.Resampling.LANCZOS)
    out = ImageEnhance.Sharpness(out).enhance(1.15)
    out = ImageEnhance.Color(out).enhance(1.04)
    return out


def add_top_bottom_gradient(img, top_alpha=110, bot_alpha=155):
    w, h = img.size
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    top_h = int(h * 0.28)
    for y in range(top_h):
        t = 1.0 - (y / top_h)
        arr[y, :, 3] = int(top_alpha * (t ** 1.5))
    bot_s = int(h * 0.68)
    for y in range(bot_s, h):
        t = (y - bot_s) / (h - bot_s)
        arr[y, :, 3] = int(bot_alpha * (t ** 1.5))
    return Image.alpha_composite(img.convert("RGBA"), Image.fromarray(arr, "RGBA"))


def draw_centered_text(draw, w, y_center, text, font_size, fill_rgb, stroke_rgb=(45, 28, 16), stroke_w=8):
    font = ImageFont.truetype(FONT_PATH, font_size, index=2)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (w - tw) // 2
    y = y_center - th // 2
    draw.text((x + 4, y + 6), text, font=font, fill=(20, 12, 8, 155))
    draw.text(
        (x, y), text, font=font,
        fill=fill_rgb + (255,),
        stroke_width=stroke_w,
        stroke_fill=stroke_rgb + (240,),
    )


def draw_badge(draw, w, y_center, text, font_size=34, bg_rgba=(255, 206, 96, 235), txt_rgb=(55, 30, 10)):
    font = ImageFont.truetype(FONT_PATH, font_size, index=2)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    px, py = 28, 12
    x0, y0 = (w - tw) // 2 - px, y_center - th // 2 - py
    x1, y1 = (w + tw) // 2 + px, y_center + th // 2 + py
    draw.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=bg_rgba, outline=(255, 255, 255, 220), width=3)
    draw.text(((w - tw) // 2, y_center - th // 2 - 3), text, font=font, fill=txt_rgb + (255,))


def build_covers():
    # Extract clean unsubtitled peak frames from Seg01 & Seg03 (v2 locked V5.0)
    f_cuddle = os.path.join(WORK_DIR, "frame_cuddle.png")
    f_touch = os.path.join(WORK_DIR, "frame_touch.png")
    f_smile = os.path.join(WORK_DIR, "frame_smile.png")

    extract_frame(os.path.join(SRC_DIR, "Seg03_V5高还原片段_16x9.mp4"), 4.60, f_cuddle)
    extract_frame(os.path.join(SRC_DIR, "Seg01_V5高还原片段_16x9.mp4"), 2.20, f_touch)
    extract_frame(os.path.join(SRC_DIR, "Seg03_V5高还原片段_16x9.mp4"), 1.25, f_smile)

    img_cuddle = Image.open(f_cuddle).convert("RGB")
    img_touch = Image.open(f_touch).convert("RGB")
    img_smile = Image.open(f_smile).convert("RGB")

    # 1. 16:9 Pure Cover (1920x1080)
    pure_16x9 = img_cuddle.resize((1920, 1080), Image.Resampling.LANCZOS)
    pure_16x9 = ImageEnhance.Sharpness(pure_16x9).enhance(1.15)
    pure_16x9.save(os.path.join(KIT_DIR, "EP13_封面_横版16x9_纯净版.png"), "PNG")

    # 2. 16:9 Titled Cinema Cover (1920x1080)
    t16 = add_top_bottom_gradient(pure_16x9, top_alpha=125, bot_alpha=160)
    d = ImageDraw.Draw(t16)
    draw_badge(d, 1920, 76, "和果果长大的日子 · EP13 温情特辑", font_size=34)
    draw_centered_text(d, 1920, 165, "当了果果爸爸之后…", 78, (255, 255, 255), stroke_w=9)
    draw_centered_text(d, 1920, 960, "原来父爱，是把所有温柔都留给小小的你", 66, (255, 232, 130), stroke_w=8)
    t16.convert("RGB").save(os.path.join(KIT_DIR, "EP13_封面_横版16x9_带标题高点击版.png"), "PNG")

    # 3. 3:4 Titled High-CTR Cover (1080x1440) - Father & Guoguo cheek-to-cheek cuddle
    base_3x4 = crop_to_aspect(img_cuddle, 1080, 1440, focus_x=0.52)
    t34 = add_top_bottom_gradient(base_3x4, top_alpha=125, bot_alpha=165)
    d2 = ImageDraw.Draw(t34)
    draw_badge(d2, 1080, 92, "和果果长大的日子 · EP13", font_size=34)
    draw_centered_text(d2, 1080, 192, "当了果果爸爸之后", 76, (255, 255, 255), stroke_w=9)
    draw_centered_text(d2, 1080, 1230, "一声“爸爸”", 84, (255, 255, 255), stroke_w=9)
    draw_centered_text(d2, 1080, 1338, "瞬间击中心口", 92, (255, 228, 108), stroke_w=10)
    t34.convert("RGB").save(os.path.join(KIT_DIR, "EP13_封面_竖版3x4_带标题高点击版.png"), "PNG")

    # 4. 3:4 Radiant Smile Close-up Cover (1080x1440)
    smile_3x4 = crop_to_aspect(img_smile, 1080, 1440, focus_x=0.62)
    tsm = add_top_bottom_gradient(smile_3x4, top_alpha=115, bot_alpha=160)
    d3 = ImageDraw.Draw(tsm)
    draw_badge(d3, 1080, 92, "治愈父爱瞬间", font_size=34, bg_rgba=(255, 168, 102, 235), txt_rgb=(255, 255, 255))
    draw_centered_text(d3, 1080, 1235, "天赐的礼物", 76, (255, 255, 255), stroke_w=9)
    draw_centered_text(d3, 1080, 1340, "你就是我的全世界", 84, (255, 232, 118), stroke_w=10)
    tsm.convert("RGB").save(os.path.join(KIT_DIR, "EP13_封面_竖版3x4_果果灿笑特写版.png"), "PNG")


def build_manuals():
    md_text = """# 《和果果长大的日子》EP13 抖音 & 微信视频号双平台首发文案与运营手册

## 一、剧集基础信息
- **剧集编号与片名**：EP13《当了果果爸爸之后》
- **首发主成片**：`和果果长大的日子_EP13_当了果果爸爸之后_16x9参考原声版.mp4`（`1920×1080`、`30fps`、`19.50s`、`-12.31 LUFS`、`0` 黑帧）
- **版权备用成片**：`和果果长大的日子_EP13_当了果果爸爸之后_16x9原创高潮配乐版.mp4`（如个别平台触发原声音乐版权提示，可无缝切换本版，零版权风险）
- **情感核心**：清晨暖阳主卧，果果小肉手轻抚爸爸脸颊奶声喊出“爸爸”，瞬间击中爸爸心口——展现父爱最柔软、最治愈的瞬间，强共情、高转发、高收藏。

---

## 二、微信视频号发布方案（主打宝爸/宝妈温情共鸣与家庭群转发）

### 1. 推荐封面
- **首选**：`EP13_封面_竖版3x4_带标题高点击版.png`（主页 `3:4` 卡片与朋友圈转发展示最暖心）
- **横屏备选**：`EP13_封面_横版16x9_带标题高点击版.png`

### 2. 推荐短标题（16 字以内）
- **方案 A（推荐）**：当了爸爸后，一声“爸爸”瞬间破防🥹
- **方案 B**：原来父爱，是把所有温柔都留给你

### 3. 正文文案（可直接复制）
```text
当了果果爸爸之后，果果就是我的全世界✨
以前总觉得当爸爸是责任，直到他伸出胖乎乎的小手摸着我的脸，奶声奶气喊出那一声“爸爸”……
那一秒，心真的瞬间融化了🥹

原来父爱，是心甘情愿把所有温柔，都留给小小的你。
孩子真的是上天赐给我最好的礼物❤️

快转发给家里的宝爸看看，他听见娃第一次叫“爸爸”时是什么反应？👇

#和果果长大的日子 #当爸爸后的我 #父爱 #人类幼崽有多治愈 #亲子温情动画 #宝爸带娃日常
```

### 4. 置顶互动神评（发布后 1 分钟内作者自评并置顶）
> `还记得宝宝第一次奶声奶气叫“爸爸”时，你们家爸爸是什么反应吗？评论区晒晒你们最破防的带娃瞬间❤️`

### 5. 黄金发布时段
- 晚间温情高峰：**`20:30–22:00`**（宝妈宝爸哄睡后最易产生情感共鸣并点赞转发）或周末早间 **`09:30–11:00`**。

---

## 三、抖音发布方案（主打高完播、高收藏与 @ 宝爸）

### 1. 推荐封面
- **首选**：`EP13_封面_竖版3x4_带标题高点击版.png`（抖音主页 `3:4` 视觉最整齐）
- **横屏全屏备选**：`EP13_封面_横版16x9_带标题高点击版.png`（配合抖音“全屏观看”电影质感拉满）

### 2. 推荐标题与文案（可直接复制）
```text
当了爸爸之后，你就是我的全世界✨ 被小肉手捧着脸喊出一声“爸爸”，再硬汉的心也会瞬间融化吧🥹 原来父爱，是把所有温柔都留给小小的你❤️ 艾特你家宝爸来看！ #和果果长大的日子 #当爸爸后的我 #父爱如山 #人类幼崽治愈瞬间 #亲子动画 #萌娃日常
```

### 3. 置顶评论
> `看到第 4 秒爸爸瞳孔震动那一瞬间，真的绷不住了🥹 艾特你家那位，看看他当年听见娃喊“爸爸”是不是也这样！`

---

## 四、物料包文件清单（`guoguo_ep13/`）
1. `和果果长大的日子_EP13_当了果果爸爸之后_16x9参考原声版.mp4` — **首发主成片**（V5.0 锁脸 1080p + 参考原声精准同步版）
2. `和果果长大的日子_EP13_当了果果爸爸之后_16x9原创高潮配乐版.mp4` — **版权备用成片**（100% 原创华语流行高潮器乐版）
3. `EP13_封面_横版16x9_带标题高点击版.png` — `1920×1080` 电影宽屏标题封面
4. `EP13_封面_横版16x9_纯净版.png` — `1920×1080` 电影宽屏纯净封面
5. `EP13_封面_竖版3x4_带标题高点击版.png` — `1080×1440` 抖音/视频号主页首推封面
6. `EP13_封面_竖版3x4_果果灿笑特写版.png` — `1080×1440` 果果治愈灿笑特写封面
7. `账号官方头像_1x1_抖音微信通用.png` — `1080×1080` V5.0 官方通用头像
8. `EP13_抖音视频号双平台首发文案与运营手册.md` — Markdown 版运营手册
9. `EP13_抖音视频号双平台首发文案与运营手册.docx` — Word 排版版运营手册
"""
    with open(os.path.join(KIT_DIR, "EP13_抖音视频号双平台首发文案与运营手册.md"), "w", encoding="utf-8") as f:
        f.write(md_text.strip() + "\n")

    doc = Document()
    doc.styles["Normal"].font.name = "Noto Sans CJK SC"
    doc.styles["Normal"].font.size = Pt(10.5)
    t = doc.add_heading("《和果果长大的日子》EP13 抖音 & 微信视频号双平台首发文案与运营手册", level=0)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER

    blocks = [
        ("一、剧集基础信息", [
            "剧集片名：EP13《当了果果爸爸之后》",
            "首发主成片：和果果长大的日子_EP13_当了果果爸爸之后_16x9参考原声版.mp4（1920×1080 | 30fps | 19.50s | -12.31 LUFS | 0 黑帧）",
            "版权备用成片：和果果长大的日子_EP13_当了果果爸爸之后_16x9原创高潮配乐版.mp4（零版权风险备用）",
        ]),
        ("二、微信视频号发布方案", [
            "首选封面：EP13_封面_竖版3x4_带标题高点击版.png（横屏备选：EP13_封面_横版16x9_带标题高点击版.png）",
            "推荐短标题：当了爸爸后，一声“爸爸”瞬间破防🥹",
            "正文文案：\n当了果果爸爸之后，果果就是我的全世界✨\n以前总觉得当爸爸是责任，直到他伸出胖乎乎的小手摸着我的脸，奶声奶气喊出那一声“爸爸”……\n那一秒，心真的瞬间融化了🥹\n\n原来父爱，是心甘情愿把所有温柔，都留给小小的你。\n孩子真的是上天赐给我最好的礼物❤️\n\n快转发给家里的宝爸看看，他听见娃第一次叫“爸爸”时是什么反应？👇\n\n#和果果长大的日子 #当爸爸后的我 #父爱 #人类幼崽有多治愈 #亲子温情动画 #宝爸带娃日常",
            "置顶神评：还记得宝宝第一次奶声奶气叫“爸爸”时，你们家爸爸是什么反应吗？评论区晒晒你们最破防的带娃瞬间❤️",
            "黄金发布时段：晚间 20:30–22:00 或周末 09:30–11:00。",
        ]),
        ("三、抖音发布方案", [
            "首选封面：EP13_封面_竖版3x4_带标题高点击版.png（全屏备选：EP13_封面_横版16x9_带标题高点击版.png）",
            "正文文案：\n当了爸爸之后，你就是我的全世界✨ 被小肉手捧着脸喊出一声“爸爸”，再硬汉的心也会瞬间融化吧🥹 原来父爱，是把所有温柔都留给小小的你❤️ 艾特你家宝爸来看！ #和果果长大的日子 #当爸爸后的我 #父爱如山 #人类幼崽治愈瞬间 #亲子动画 #萌娃日常",
            "置顶评论：看到第 4 秒爸爸瞳孔震动那一瞬间，真的绷不住了🥹 艾特你家那位，看看他当年听见娃喊“爸爸”是不是也这样！",
        ]),
        ("四、物料包文件清单", [
            "1. 和果果长大的日子_EP13_当了果果爸爸之后_16x9参考原声版.mp4（首发主成片）",
            "2. 和果果长大的日子_EP13_当了果果爸爸之后_16x9原创高潮配乐版.mp4（版权备用成片）",
            "3. EP13_封面_横版16x9_带标题高点击版.png & 纯净版.png（1920×1080）",
            "4. EP13_封面_竖版3x4_带标题高点击版.png & 果果灿笑特写版.png（1080×1440）",
            "5. 账号官方头像_1x1_抖音微信通用.png（1080×1080）",
            "6. EP13_抖音视频号双平台首发文案与运营手册.md / .docx",
        ]),
    ]
    for h, items in blocks:
        doc.add_heading(h, level=1)
        for it in items:
            p = doc.add_paragraph(it, style="List Bullet")
            p.paragraph_format.space_after = Pt(4)
    doc.save(os.path.join(KIT_DIR, "EP13_抖音视频号双平台首发文案与运营手册.docx"))


def main():
    print("1. Copying primary & backup masters + avatar...")
    shutil.copy2(
        os.path.join(SRC_DIR, "和果果长大的日子_EP13_当了果果爸爸之后_16x9参考原声版.mp4"),
        os.path.join(KIT_DIR, "和果果长大的日子_EP13_当了果果爸爸之后_16x9参考原声版.mp4"),
    )
    shutil.copy2(
        os.path.join(SRC_DIR, "和果果长大的日子_EP13_当了果果爸爸之后_16x9高还原电影版.mp4"),
        os.path.join(KIT_DIR, "和果果长大的日子_EP13_当了果果爸爸之后_16x9原创高潮配乐版.mp4"),
    )
    shutil.copy2(AVATAR_SRC, os.path.join(KIT_DIR, "账号官方头像_1x1_抖音微信通用.png"))

    print("2. Building 16:9 & 3:4 covers...")
    build_covers()

    print("3. Building Douyin & WeChat Channels manuals (MD + DOCX)...")
    build_manuals()

    print("4. Packing ZIP...")
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(KIT_DIR)):
            fp = os.path.join(KIT_DIR, fn)
            if os.path.isfile(fp):
                zf.write(fp, arcname=os.path.join("guoguo_ep13", fn))

    print("=== EP13 LAUNCH KIT COMPLETE ===")
    for fn in sorted(os.listdir(KIT_DIR)):
        print(f"  guoguo_ep13/{fn} ({os.path.getsize(os.path.join(KIT_DIR, fn))/1024:.1f} KB)")
    print(f"ZIP: {ZIP_PATH} ({os.path.getsize(ZIP_PATH)/(1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
