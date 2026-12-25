import os
import shutil
import subprocess
import zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

DELIV_ROOT = "/workspace/deliverables"
SRC_DIR = os.path.join(DELIV_ROOT, "ep12_pumpkin_spoon_9x16")
KIT_DIR = os.path.join(DELIV_ROOT, "guoguo_ep12")
ZIP_PATH = os.path.join(DELIV_ROOT, "和果果长大的日子_EP12_抖音微信双平台首发物料包.zip")
WORK_DIR = "/workspace/ep12_kit_work"
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

os.makedirs(KIT_DIR, exist_ok=True)
os.makedirs(WORK_DIR, exist_ok=True)


def run(cmd):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {' '.join(cmd)}\n{res.stderr}")
    return res


def extract_frame(video_path, ts, out_png):
    run([
        "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", video_path,
        "-frames:v", "1", "-q:v", "1", out_png,
    ])


def crop_to_aspect(img, target_w, target_h, focus_y=0.45):
    w, h = img.size
    target_ratio = target_w / target_h
    cur_ratio = w / h
    if cur_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        box = (left, 0, left + new_w, h)
    else:
        new_h = int(w / target_ratio)
        top = int((h - new_h) * focus_y)
        top = max(0, min(h - new_h, top))
        box = (0, top, w, top + new_h)
    cropped = img.crop(box).resize((target_w, target_h), Image.Resampling.LANCZOS)
    cropped = ImageEnhance.Sharpness(cropped).enhance(1.15)
    cropped = ImageEnhance.Color(cropped).enhance(1.04)
    return cropped


def add_top_bottom_gradient(img, top_alpha=115, bot_alpha=145):
    w, h = img.size
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    top_h = int(h * 0.28)
    for y in range(top_h):
        t = 1.0 - (y / top_h)
        arr[y, :, 3] = int(top_alpha * (t ** 1.5))
    bot_start = int(h * 0.72)
    for y in range(bot_start, h):
        t = (y - bot_start) / (h - bot_start)
        arr[y, :, 3] = int(bot_alpha * (t ** 1.5))
    overlay = Image.fromarray(arr, "RGBA")
    return Image.alpha_composite(img.convert("RGBA"), overlay)


def draw_centered_text(draw, w, y_center, text, font_size, fill_rgb, stroke_rgb=(45, 28, 16), stroke_w=8):
    font = ImageFont.truetype(FONT_PATH, font_size, index=2)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (w - tw) // 2
    y = y_center - th // 2
    draw.text((x + 4, y + 6), text, font=font, fill=(20, 12, 8, 160))
    draw.text(
        (x, y),
        text,
        font=font,
        fill=fill_rgb + (255,),
        stroke_width=stroke_w,
        stroke_fill=stroke_rgb + (245,),
    )


def draw_badge(draw, w, y_center, text, font_size=34, bg_rgba=(255, 198, 66, 235), txt_rgb=(55, 30, 10)):
    font = ImageFont.truetype(FONT_PATH, font_size, index=2)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x, pad_y = 28, 12
    x0 = (w - tw) // 2 - pad_x
    y0 = y_center - th // 2 - pad_y
    x1 = (w + tw) // 2 + pad_x
    y1 = y_center + th // 2 + pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=bg_rgba, outline=(255, 255, 255, 220), width=3)
    draw.text(((w - tw) // 2, y_center - th // 2 - 3), text, font=font, fill=txt_rgb + (255,))


def build_visual_assets():
    # 1. Extract clean unsubtitled peak frames
    f_shot04 = os.path.join(WORK_DIR, "frame_shot04.png")
    f_shot02 = os.path.join(WORK_DIR, "frame_shot02.png")
    extract_frame(os.path.join(SRC_DIR, "Shot04_v2_视频_纯真歪头露龈甜笑_9x16.mp4"), 2.60, f_shot04)
    extract_frame(os.path.join(SRC_DIR, "Shot02_视频_鼓腮摇手指扭头_9x16.mp4"), 0.85, f_shot02)

    img04 = Image.open(f_shot04).convert("RGB")
    img02 = Image.open(f_shot02).convert("RGB")

    # A. 3:4 Pure Cover (1080x1440)
    pure_3x4 = crop_to_aspect(img04, 1080, 1440, focus_y=0.38)
    pure_3x4.save(os.path.join(KIT_DIR, "EP12_封面_竖版3x4_纯净版.png"), "PNG")

    # B. 3:4 Titled High-CTR Cover (1080x1440)
    titled_3x4 = add_top_bottom_gradient(pure_3x4, top_alpha=125, bot_alpha=155)
    d = ImageDraw.Draw(titled_3x4)
    draw_badge(d, 1080, 88, "和果果长大的日子 · EP12", font_size=34)
    draw_centered_text(d, 1080, 185, "同一勺南瓜泥", 74, (255, 255, 255), stroke_w=9)
    draw_centered_text(d, 1080, 1235, "爸喂：先验验毒", 78, (255, 255, 255), stroke_w=9)
    draw_centered_text(d, 1080, 1340, "妈喂：真香！！", 92, (255, 224, 92), stroke_w=10)
    titled_3x4.convert("RGB").save(os.path.join(KIT_DIR, "EP12_封面_竖版3x4_带标题版.png"), "PNG")

    # C. 3:4 Meme Close-up Cover (1080x1440) from Shot 02
    meme_base = crop_to_aspect(img02, 1080, 1440, focus_y=0.40)
    meme_3x4 = add_top_bottom_gradient(meme_base, top_alpha=110, bot_alpha=160)
    d2 = ImageDraw.Draw(meme_3x4)
    draw_badge(d2, 1080, 88, "人类幼崽双标现场", font_size=34, bg_rgba=(255, 118, 92, 235), txt_rgb=(255, 255, 255))
    draw_centered_text(d2, 1080, 1230, "同样一把勺子", 76, (255, 255, 255), stroke_w=9)
    draw_centered_text(d2, 1080, 1335, "咋还双标呢？！", 88, (255, 232, 102), stroke_w=10)
    meme_3x4.convert("RGB").save(os.path.join(KIT_DIR, "EP12_封面_竖版3x4_表情包特写版.png"), "PNG")

    # D. 9:16 Fullscreen Titled Cover (1080x1920) for Douyin / WeChat Channels native full-screen
    full_base = img04.resize((1080, 1920), Image.Resampling.LANCZOS)
    full_base = ImageEnhance.Sharpness(full_base).enhance(1.15)
    full_9x16 = add_top_bottom_gradient(full_base, top_alpha=130, bot_alpha=150)
    d3 = ImageDraw.Draw(full_9x16)
    draw_badge(d3, 1080, 185, "和果果长大的日子 · EP12", font_size=36)
    draw_centered_text(d3, 1080, 295, "妈喂是山珍海味", 84, (255, 232, 102), stroke_w=10)
    draw_centered_text(d3, 1080, 400, "爸喂是毒药试菜", 82, (255, 255, 255), stroke_w=10)
    draw_centered_text(d3, 1080, 1520, "同一勺南瓜泥的家庭地位", 62, (255, 245, 210), stroke_w=8)
    full_9x16.convert("RGB").save(os.path.join(KIT_DIR, "EP12_封面_竖版9x16_抖音视频号全屏标题版.png"), "PNG")

    # E. 1:1 Official Account Avatar (1080x1080) - tight crop on Guoguo's beaming innocent smile
    w, h = img04.size  # 720x1280
    # Guoguo's head & upper bib sits roughly x: 0..450, y: 400..850
    crop_size = 440
    cx, cy = 225, 625
    x0 = max(0, cx - crop_size // 2)
    y0 = max(0, cy - crop_size // 2)
    avatar = img04.crop((x0, y0, x0 + crop_size, y0 + crop_size)).resize((1080, 1080), Image.Resampling.LANCZOS)
    avatar = ImageEnhance.Sharpness(avatar).enhance(1.18)
    avatar = ImageEnhance.Color(avatar).enhance(1.05)
    avatar.save(os.path.join(KIT_DIR, "账号官方头像_1x1_抖音微信通用.png"), "PNG")


def build_manuals():
    md_text = """# 《和果果长大的日子》EP12 抖音 & 微信视频号双平台首发文案与运营手册

## 一、剧集基础信息
- **剧集编号与片名**：EP12《妈喂是山珍海味，爸喂是毒药试菜》
- **正片文件**：`和果果长大的日子_EP12_妈喂是山珍海味爸喂是毒药试菜_9x16竖版.mp4`
- **技术规格**：`1080×1920`（`9:16` 竖屏）| `30fps` | `15.00s` | `-12.63 LUFS` | `-1.50 dBTP` | `0` 黑帧
- **核心爆点**：0 秒冲突钩子（爸爸喂饭被皱眉斜眼“验毒”）→ 鼓腮摇手指傲娇拉黑 → 妈妈接过**同一把勺子** 0.5 秒真香狂炫 → 结尾纯真无齿露龈甜笑 vs 爸爸垂眉委屈石化。

---

## 二、微信视频号发布方案（主打宝妈/家庭转发与评论共鸣）

### 1. 推荐封面
- **首选**：`EP12_封面_竖版3x4_带标题版.png`（信息流与主页 `3:4` 展示最完整、反差感最强）
- **备选**：`EP12_封面_竖版3x4_表情包特写版.png`（适合主页瀑布流差异化测试）

### 2. 推荐短标题（16 字以内，显示在卡片底部）
- **方案 A（推荐）**：同一勺饭，爸喂试毒妈喂真香😂
- **方案 B**：9个月宝宝的双标现场有多绝

### 3. 正文文案（可直接复制）
```text
同样一把勺子，同样一口南瓜泥，
爸爸喂：皱眉、斜眼、摇小手指、直接扭头拉黑🙅‍♂️
妈妈接过来：0.5 秒亮眼真香，炫完还歪头冲老爸甜笑呀🥰

爸爸：“我就想问一句，我手上有毒吗？😭”
果然在娃心里，爸爸和妈妈根本不是一个物种……

你们家娃也是这么双标吗？快转发给家里的“工具人爸爸”看看！👇

#和果果长大的日子 #萌娃日常 #人类幼崽双标现场 #宝妈日常 #爸爸带娃 #亲子搞笑动画
```

### 4. 置顶互动神评（发布后 1 分钟内作者自评并置顶）
> `果果爸含泪提问：到底是我拿勺子的姿势不对，还是我的脸不对？😭 你家娃对爸妈最双标的一件事是什么？评论区让我平衡一下！`

### 5. 视频号发布节奏建议
- **黄金发布时段**：工作日 `12:00–13:00`（午休刷视频高峰）或 `20:00–21:30`（晚间哄睡后宝妈高频活跃期）；周末 `10:00–11:30`。
- **冷启动互动动作**：发布后前 30 分钟内积极回复每一条宝妈/宝爸晒娃评论，引导评论区自然讨论“爸爸带娃地位”。

---

## 三、抖音发布方案（主打完播率、复播率与 @ 另一半）

### 1. 推荐封面
- **首选**：`EP12_封面_竖版3x4_带标题版.png`（抖音个人主页 `3:4` 封面区对齐最利落）
- **全屏信息流备选**：`EP12_封面_竖版9x16_抖音视频号全屏标题版.png`

### 2. 推荐标题与文案（可直接复制）
```text
家庭地位一目了然！同一勺饭，爸喂达咩、妈喂真香😂 结尾果果那无辜的小甜笑直接给老爸整破防了！艾特你家那个喂饭永远被嫌弃的爸爸来看👇 #和果果长大的日子 #双标萌娃 #人类幼崽有多可爱 #亲子动画 #带娃日常 #搞笑萌娃
```

### 3. 置顶评论（引导 @ 转发与复播）
> `注意看第 8 秒，妈妈接过的是【同一把勺子、同一口饭】😂 艾特你家娃他爸，看看是不是同款家庭地位！`

### 4. 抖音推流运营要点
- **完播钩子**：15 秒超短高密度节奏 + 结尾无黑帧，利于循环复播拉升完播率。
- **话题组合**：大流量泛标签（`#带娃日常` `#人类幼崽有多可爱`）+ 精准垂类标签（`#亲子动画` `#双标萌娃`）+ 专属 IP 标签（`#和果果长大的日子`）。

---

## 四、物料包文件清单
1. `和果果长大的日子_EP12_妈喂是山珍海味爸喂是毒药试菜_9x16竖版.mp4` — `1080×1920` 竖版成片母带
2. `EP12_封面_竖版3x4_纯净版.png` — `1080×1440` 纯净无字高清封面
3. `EP12_封面_竖版3x4_带标题版.png` — `1080×1440` 高点击对比标题封面（双平台首推）
4. `EP12_封面_竖版3x4_表情包特写版.png` — `1080×1440` 鼓腮摇手指表情包特写封面
5. `EP12_封面_竖版9x16_抖音视频号全屏标题版.png` — `1080×1920` 全屏标题封面
6. `账号官方头像_1x1_抖音微信通用.png` — `1080×1080` V5.0 果果露龈甜笑官方头像
7. `EP12_抖音视频号双平台首发文案与运营手册.md` — Markdown 版运营手册
8. `EP12_抖音视频号双平台首发文案与运营手册.docx` — Word 排版版运营手册
"""
    md_path = os.path.join(KIT_DIR, "EP12_抖音视频号双平台首发文案与运营手册.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_text.strip() + "\n")

    # Build clean formatted DOCX
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Noto Sans CJK SC"
    style.font.size = Pt(10.5)

    title_p = doc.add_heading("《和果果长大的日子》EP12 抖音 & 微信视频号双平台首发文案与运营手册", level=0)
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sections = [
        ("一、剧集基础信息", [
            "剧集片名：EP12《妈喂是山珍海味，爸喂是毒药试菜》",
            "成片规格：1080×1920（9:16 竖屏）| 30fps | 15.00s | -12.63 LUFS | -1.50 dBTP | 0 黑帧",
            "核心看点：爸爸喂饭被皱眉斜眼“验毒” → 鼓腮摇手指傲娇拉黑 → 妈妈接过同一把勺子 0.5 秒真香狂炫 → 结尾纯真无齿露龈甜笑 vs 爸爸垂眉委屈石化。",
        ]),
        ("二、微信视频号发布方案", [
            "首选封面：EP12_封面_竖版3x4_带标题版.png（备选：EP12_封面_竖版3x4_表情包特写版.png）",
            "推荐短标题：同一勺饭，爸喂试毒妈喂真香😂",
            "正文文案：\n同样一把勺子，同样一口南瓜泥，\n爸爸喂：皱眉、斜眼、摇小手指、直接扭头拉黑🙅‍♂️\n妈妈接过来：0.5 秒亮眼真香，炫完还歪头冲老爸甜笑呀🥰\n\n爸爸：“我就想问一句，我手上有毒吗？😭”\n果然在娃心里，爸爸和妈妈根本不是一个物种……\n\n你们家娃也是这么双标吗？快转发给家里的“工具人爸爸”看看！👇\n\n#和果果长大的日子 #萌娃日常 #人类幼崽双标现场 #宝妈日常 #爸爸带娃 #亲子搞笑动画",
            "置顶神评：果果爸含泪提问：到底是我拿勺子的姿势不对，还是我的脸不对？😭 你家娃对爸妈最双标的一件事是什么？评论区让我平衡一下！",
            "黄金发布时段：工作日 12:00–13:00 或 20:00–21:30；周末 10:00–11:30。",
        ]),
        ("三、抖音发布方案", [
            "首选封面：EP12_封面_竖版3x4_带标题版.png（全屏备选：EP12_封面_竖版9x16_抖音视频号全屏标题版.png）",
            "正文文案：\n家庭地位一目了然！同一勺饭，爸喂达咩、妈喂真香😂 结尾果果那无辜的小甜笑直接给老爸整破防了！艾特你家那个喂饭永远被嫌弃的爸爸来看👇 #和果果长大的日子 #双标萌娃 #人类幼崽有多可爱 #亲子动画 #带娃日常 #搞笑萌娃",
            "置顶评论：注意看第 8 秒，妈妈接过的是【同一把勺子、同一口饭】😂 艾特你家娃他爸，看看是不是同款家庭地位！",
        ]),
        ("四、物料包文件清单", [
            "1. 和果果长大的日子_EP12_妈喂是山珍海味爸喂是毒药试菜_9x16竖版.mp4（正片母带）",
            "2. EP12_封面_竖版3x4_纯净版.png（1080×1440 纯净封面）",
            "3. EP12_封面_竖版3x4_带标题版.png（1080×1440 首推标题封面）",
            "4. EP12_封面_竖版3x4_表情包特写版.png（1080×1440 表情包特写封面）",
            "5. EP12_封面_竖版9x16_抖音视频号全屏标题版.png（1080×1920 全屏标题封面）",
            "6. 账号官方头像_1x1_抖音微信通用.png（1080×1080 官方头像）",
            "7. EP12_抖音视频号双平台首发文案与运营手册.md / .docx（双格式运营手册）",
        ]),
    ]

    for heading, items in sections:
        doc.add_heading(heading, level=1)
        for item in items:
            p = doc.add_paragraph(item, style="List Bullet")
            p.paragraph_format.space_after = Pt(4)

    docx_path = os.path.join(KIT_DIR, "EP12_抖音视频号双平台首发文案与运营手册.docx")
    doc.save(docx_path)


def main():
    print("1. Copying final 9:16 master MP4 into guoguo_ep12/...")
    src_mp4 = os.path.join(SRC_DIR, "和果果长大的日子_EP12_妈喂是山珍海味爸喂是毒药试菜_9x16竖版.mp4")
    dst_mp4 = os.path.join(KIT_DIR, "和果果长大的日子_EP12_妈喂是山珍海味爸喂是毒药试菜_9x16竖版.mp4")
    shutil.copy2(src_mp4, dst_mp4)

    print("2. Generating 3:4 & 9:16 covers + 1:1 official avatar...")
    build_visual_assets()

    print("3. Generating Douyin & WeChat Channels launch manuals (MD + DOCX)...")
    build_manuals()

    print("4. Packing ZIP archive...")
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname in sorted(os.listdir(KIT_DIR)):
            full = os.path.join(KIT_DIR, fname)
            if os.path.isfile(full):
                zf.write(full, arcname=os.path.join("guoguo_ep12", fname))

    print("=== LAUNCH KIT COMPLETE ===")
    for fname in sorted(os.listdir(KIT_DIR)):
        sz = os.path.getsize(os.path.join(KIT_DIR, fname))
        print(f"  guoguo_ep12/{fname} ({sz / 1024:.1f} KB)")
    print(f"ZIP: {ZIP_PATH} ({os.path.getsize(ZIP_PATH) / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
