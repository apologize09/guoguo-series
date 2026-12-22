import os, wave, shutil, zipfile, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT_ROOT = "/workspace/deliverables/guoguo_voice_sfx_library"
SFX_OUT = os.path.join(OUT_ROOT, "01_果果八大情绪精选真婴儿音效库_18条WAV")
VOX_OUT = os.path.join(OUT_ROOT, "02_果果四大开口配音路线候选样音_6条WAV")
EXPR_DIR = "/workspace/deliverables/guoguo_expression_bible"
SR = 48000
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SC_IDX = 2

def extract_seg(src, st, du):
    tmp = "/tmp/tmp_vseg.wav"
    subprocess.run([
        "ffmpeg", "-y", "-ss", f"{st:.3f}", "-i", src, "-t", f"{du:.3f}",
        "-af", "highpass=f=140,lowpass=f=9200,afftdn=nf=-24",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", tmp
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(tmp, "rb") as wf:
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768.0
    nf = min(int(0.025 * SR), len(pcm) // 4)
    if nf > 1:
        ramp = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, nf, dtype=np.float32)))[:, None]
        pcm[:nf] *= ramp
        pcm[-nf:] *= ramp[::-1]
    return pcm

def save_norm(pcm, dst, peak=0.75):
    pk = float(np.max(np.abs(pcm)))
    if pk > 1e-4:
        pcm = pcm * (peak / pk)
    pcm = np.clip(pcm, -0.95, 0.95)
    with wave.open(dst, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((pcm * 32767.0).astype(np.int16).tobytes())
    return len(pcm) / float(SR)

# Clean V2A: pure solo "妈妈抱抱" from video(13) 7.94s..8.96s (zero Mom "呀" bleed!)
v2a_p = os.path.join(VOX_OUT, "V2A_路线B原片纯干声_仲颗小石榴10.9万赞_迷糊喊妈妈抱抱.wav")
# remove old V2A/V3A filenames if different
for fn in os.listdir(VOX_OUT):
    if fn.startswith(("V2A_", "V3A_")):
        os.remove(os.path.join(VOX_OUT, fn))

d_v2a = save_norm(extract_seg("/workspace/userdata/video(13).mp4", 7.94, 1.04), v2a_p)

# Clean V3A: pure solo 5.15s voiceprint master from video(16) (16.02..19.10 + 20.30..22.32, zero Dad overlap!)
p1 = extract_seg("/workspace/userdata/video(16).mp4", 16.02, 3.08)
gap = np.zeros((int(0.18 * SR), 2), dtype=np.float32)
p2 = extract_seg("/workspace/userdata/video(16).mp4", 20.30, 2.02)
v3a_p = os.path.join(VOX_OUT, "V3A_路线C纯干声声纹母带_是抱抱乐呀338%转发_爸爸走开我的(5.3秒纯独白).wav")
d_v3a = save_norm(np.concatenate([p1, gap, p2], axis=0), v3a_p)

print(f"Cleaned V2A solo: {d_v2a:.2f}s | Cleaned V3A solo voiceprint: {d_v3a:.2f}s")

vox_items = [
    ("V1", os.path.join(VOX_OUT, "V1_路线A_纯9月龄0台词真婴儿原声派(多米记录模式).wav"),
     "03_撒娇_黏人揉奶膘讨抱_标准参考图.png",
     "路线 V1｜0台词纯真婴儿原声派", "（多米记录模式：撒娇唔～ + 傲娇哼！ + 咯咯笑）",
     "果果0人话台词，全靠18条真婴儿生理原声+内心OS字幕，零AI说话机械感"),
    ("V2A", v2a_p,
     "07_迷糊困倦_闭眼贴妈拱怀_标准参考图.png",
     "路线 V2-A｜10.9万赞@仲颗小石榴原声", "（半开口萌宝：90%原声 + 关键1秒迷糊“妈妈抱抱”）",
     "已剥离背景人声纯独白！平时用婴儿原声，高潮蹦2-4字气声叠词对口型"),
    ("V2B", os.path.join(VOX_OUT, "V2B_路线B自研纯净母带_1岁软糯气声叠词_妈妈抱抱(可对口型).wav"),
     "03_撒娇_黏人揉奶膘讨抱_标准参考图.png",
     "路线 V2-B｜本地合成软糯叠词参考", "（内置TTS+声道塑形：“妈妈抱抱～妈妈是我的”）",
     "100%零底噪本地直出干声，可无限写新词，但自然度略逊于真人萌娃采样"),
    ("V3A", v3a_p,
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png",
     "路线 V3-A｜338%转发比是抱抱乐呀纯独白", "（5.3秒纯净声纹母带：“爸爸走开！是我妈妈！我的！”）",
     "已剔除爸爸插话生成5.3秒纯独白母带！可直接用于声音复刻克隆+对口型"),
    ("V3B", os.path.join(VOX_OUT, "V3B_路线C自研纯净母带_1.5岁奶凶护妈短句_爸爸走开我的哼(可对口型).wav"),
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png",
     "路线 V3-B｜本地合成奶凶短句参考", "（内置TTS+幼崽塑形：“妈妈抱…爸爸走开！我的！哼！”）",
     "重音节奏清晰、零底噪，适合在本地直接驱动口型同步"),
    ("V4", os.path.join(VOX_OUT, "V4_路线D对比参考_想想想啥呢Zzz_2.5岁流利童声长句.wav"),
     "08_傲娇得意_窝妈怀里斜眼哼_标准参考图.png",
     "路线 V4｜2.5岁大童流利长句参考", "（想想想啥呢Zzz：“不给我吃糖，我要离家出走！”）",
     "完整长句清晰童声，适合2-3岁反骨仔段子剧（与9-12月龄小月龄定位不同）"),
]

# Rebuild 试听片2 with clean 2-line title layout
f_ban = ImageFont.truetype(FONT_BOLD, 30, index=SC_IDX)
f_tit = ImageFont.truetype(FONT_BOLD, 34, index=SC_IDX)
f_sub = ImageFont.truetype(FONT_BOLD, 24, index=SC_IDX)
f_dsc = ImageFont.truetype(FONT_REG, 22, index=SC_IDX)
f_tip = ImageFont.truetype(FONT_BOLD, 25, index=SC_IDX)

tmp_dir = "/tmp/aud_v2"
os.makedirs(tmp_dir, exist_ok=True)
concat_txt = "/tmp/concat_v2_clean.txt"
vid2 = os.path.join(OUT_ROOT, "试听片2_果果四大开口配音路线对比试听(V1至V4).mp4")

with open(concat_txt, "w") as cf:
    for i, (code, wav_p, eimg, t1, t2, desc) in enumerate(vox_items):
        with wave.open(wav_p, "rb") as wf:
            dur_s = wf.getnframes() / float(wf.getframerate())
        seg_dur = max(1.60, dur_s + 0.45)
        canvas = Image.new("RGB", (1280, 720), (248, 243, 234))
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, 1280, 68], fill=(46, 30, 18))
        d.text((36, 16), "果果 3.0 四大配音路线对比试听（V1零台词 / V2叠词 / V3短句 / V4长句）", font=f_ban, fill=(255, 243, 209))
        d.text((1040, 18), f"进度：{i+1} / {len(vox_items)}", font=f_dsc, fill=(220, 198, 168))

        im = Image.open(os.path.join(EXPR_DIR, eimg)).resize((450, 600), Image.Resampling.LANCZOS)
        canvas.paste(im, (42, 92))

        d.rounded_rectangle([524, 92, 1238, 692], radius=22, fill=(255, 255, 255), outline=(228, 214, 196), width=3)
        d.rounded_rectangle([554, 118, 720, 174], radius=12, fill=(198, 92, 42))
        d.text((576, 126), f"编号 {code}", font=f_ban, fill=(255, 255, 255))
        d.text((554, 192), t1, font=f_tit, fill=(45, 28, 14))
        d.text((554, 240), t2, font=f_sub, fill=(150, 82, 34))
        d.text((554, 286), desc[:28], font=f_dsc, fill=(95, 72, 52))
        if len(desc) > 28:
            d.text((554, 318), desc[28:], font=f_dsc, fill=(95, 72, 52))

        d.rounded_rectangle([554, 375, 1208, 565], radius=14, fill=(252, 248, 242), outline=(235, 224, 208), width=2)
        with wave.open(wav_p, "rb") as wf:
            raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2)[:, 0] / 32768.0
        n_bars = 120
        chunk = max(1, len(raw) // n_bars)
        mid_y = 470
        for b in range(n_bars):
            sl = raw[b * chunk:(b + 1) * chunk]
            amp = float(np.max(np.abs(sl))) if len(sl) else 0.0
            bh = max(4, int(amp * 82))
            bx = 574 + b * 5
            d.line([(bx, mid_y - bh), (bx, mid_y + bh)], fill=(214, 108, 48), width=3)

        d.text((554, 605), f"时长：{dur_s:.2f} 秒  ｜  直接回复「选 {code}」即可锁定路线", font=f_tip, fill=(168, 76, 30))
        img_p = f"{tmp_dir}/c_{code}.png"
        canvas.save(img_p)

        pad_wav = f"{tmp_dir}/p_{code}.wav"
        subprocess.run(["ffmpeg", "-y", "-i", wav_p, "-af", f"apad=pad_dur=0.45,atrim=0:{seg_dur:.3f}", "-ar", "48000", "-ac", "2", pad_wav],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        seg_p = f"{tmp_dir}/s_{code}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", img_p, "-i", pad_wav,
            "-t", f"{seg_dur:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", seg_p
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cf.write(f"file '{seg_p}'\n")

subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-movflags", "+faststart", "-c", "copy", vid2],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
shutil.copy2(vid2, "/workspace/deliverables/试听片2_果果四大开口配音路线对比试听(V1至V4).mp4")

# Write comprehensive Selection & Lip-Sync SOP Handbook (.md + .docx)
md_doc = """# 《和果果长大的日子》果果 3.0 音效配音库选型清单与「先音后画 · 口型同步」制片手册

## 一、爆款“声音先行 + 专门口型同步”工业化SOP总结

拆解 `@仲颗小石榴`（10.9万赞）、`是抱抱乐呀`（338%转发比）、`多米记录` 与海外 22万粉爆款 `babypodcast` 的声音制作逻辑，全网头部团队全部遵循 **「先定干声，再以音驱画 + 专门对口型」** 三步铁律：

1. **第一步：先锁配音与生理音效干声（Audio-First）**
   - 开拍任何分镜前，先导出每句对白与果果反应的独立无底噪 `.wav` 干声，精确测量每句台词的起止毫秒（例如 `1.35s` 还是 `2.80s`），以此反向决定分镜时长，彻底消灭以前“为了等台词说完多留 1 秒呆滞废帧”或“句尾被切断”的问题。
2. **第二步：按“生理发声状态”生成基础表演画面**
   - 闭嘴哼唧/冷哼（如 `S04` 委屈忍哭、`S13` 深V奶凶、`S18` 傲娇冷哼）：传入闭嘴/撇嘴标准表情母图，锁死嘴部不乱张合；
   - 张嘴大笑/哭喊/说话（如 `S01` 银铃大笑、`V2` 喊“妈妈抱抱”、`V3` 喊“爸爸走开”）：传入张口态标准母图生成基础头部动态。
3. **第三步：对重要对白使用专门的口型同步工具（Dedicated Lip-Sync）**
   - **工作台内直出管线**：将定稿纯净干声 `.wav` 直接作为参考声纹（`audio_reference`）传入图生视频模型，一步生成与中文音节帧级对齐的唇形与面部微动（果果爸妈暂定沿用已提取的纯净参考声纹，待您后续随时确认或调整）。
   - **外部专业专门对口型工具矩阵（适合您在本地/外部管线对关键特写做二次精修）**：
     - **可灵 AI「对口型（Lip-Sync）」**：官方原生支持 **3D 卡通与 2D 动画角色**，先生成高质量 3D 萌娃表演视频，再上传定稿配音 WAV 做音频插帧唇形同步，重难点中文辅音（如 `b/p/m`“抱抱、妈妈”）闭合极准。
     - **Hedra（Character-3）**：海外 AI 婴儿播客顶流同款，擅长输入单张 3D 宝宝特写 + 配音音频，同时驱动唇形、眉毛起伏与眼神微表情。
     - **即梦 AI「对口型 / 动作模仿」& 剪映 AI 对口型**：国内抖音/视频号萌娃号高频工具，支持一键绑定角色图片/视频与自定义奶音轨。
     - **开源本地私有化方案 `LatentSync`**：字节开源端到端潜在扩散唇形同步框架（集成 Whisper 梅尔频谱特征，中文口型还原度高，单卡 8G–18G 显存可本地批量跑）。

---

## 二、Part A：果果八大核心情绪「真婴儿生理音效库」（共 18 条 WAV，已一一配对 3.0 表情母图）

您可直接点开 **`试听片1_果果八大情绪18条精选真婴儿音效库试听.mp4`** 边看果果对应表情边听声音（所有独立 `.wav` 均已去底噪、统一暖频 EQ 并归档于 `01_果果八大情绪精选真婴儿音效库_18条WAV/`）：

| 编号 | 对应情绪 | 音效名称与听感特征 | 真实提取/制作来源 | 推荐适用镜头 |
|---|---|---|---|---|
| `S01` | 01 开心 | **魔性连串银铃大笑**（2.95s） | 多米记录 6939赞零配乐原声 | 全片高潮逗乐、月牙笑眼狂喜特写 |
| `S02` | 01 开心 | **清脆咯咯甜笑**（2.20s） | 果果 V4 经典真奶音母带 | 看到妈妈进门、被举高高开心反应 |
| `S03` | 01 开心 | **怀里软糯短促轻笑**（0.58s） | 果果 V4 经典真奶音母带 | 贴妈妈脸颊微甜一笑 |
| `S04` | 02 委屈 | **忍哭前短促抽泣声**（0.90s） | 多米打针爆款蓄泪原声 | 八字眉眼眶蓄泪、鸭子扁嘴忍哭瞬间 |
| `S05` | 02 委屈 | **埋肩委屈奶哭抽噎**（2.55s） | 多米打针爆款扑怀原声 | 受委屈后扑进妈妈肩窝抽泣求哄 |
| `S06` | 02 委屈 | **小奶猫呜咽撒娇哭声**（2.60s） | `@仲颗小石榴` 1.9万赞同款 | 走丢/找不到妈妈的催泪高共情镜头 |
| `S07` | 03 撒娇 | **软糯吧唧小嘴蹭脸声**（2.65s） | 多米 6939赞零配乐贴肤原声 | 奶膘贴妈妈脸颊蹭蹭、啃脸叫早 |
| `S08` | 03 撒娇 | **仰头软糯拉长“唔～”**（0.72s） | `是抱抱乐呀` 338%转发比零底噪原声 | 妈妈 POV 俯拍果果歪头狗狗眼求抱 |
| `S09` | 03 撒娇 | **急切“啊呀！”唤妈声**（1.85s） | 多米 6939赞零配乐原声 | 伸出两只小肉手急着要妈妈抱 |
| `S10` | 04 惊讶 | **呆萌吃惊“啊噢”声**（0.52s） | 果果 V4 经典真奶音母带 | 105mm 圆眼小O嘴瞳孔地震定格 |
| `S11` | 04 惊讶 | **突然惊醒呆滞小吸气音**（0.75s） | `是抱抱乐呀` 爆款第7秒原声 | 半夜抓包爸妈悄悄话猛睁眼瞬间 |
| `S12` | 05 害羞 | **捧脸含蓄偷笑小奶音**（0.64s） | 暖频柔化定制奶笑 | 被夸奖后缩肩双手捧红脸颊偷瞄 |
| `S13` | 06 奶凶 | **深V皱眉短促“嗯！”**（0.68s） | 果果 V4 经典真奶音母带 | 举五指“达咩”手势警告老爸 |
| `S14` | 06 奶凶 | **吃醋鼓腮鼻孔喷气哼声**（1.45s） | `是抱抱乐呀` 爆款第10秒原声 | 惊讶转深V奶凶鼓腮包子的渐变过程 |
| `S15` | 06 奶凶 | **使出吃奶劲掰手发力音**（1.75s） | 果果 V4 经典真奶音母带 | 用力掰开老爸手、推开老爸脸 |
| `S16` | 06 奶凶 | **一巴掌糊嘴得意奶音**（1.45s） | 果果 V4 经典真奶音母带 | 小肉掌糊老爸嘴、占领纸箱/妈妈 |
| `S17` | 07 迷糊 | **睡梦闭眼拱怀奶哼声**（0.95s） | `@仲颗小石榴` 10.9万赞开场原声 | 第0秒开场闭眼往妈妈怀里拱 |
| `S18` | 08 傲娇 | **窝妈怀里斜眼冷“哼！”**（0.72s） | `是抱抱乐呀` 结尾零底噪绝杀原声 | 在妈妈怀里冲老爸挑眉斜眼宣示主权 |

---

## 三、Part B：果果「开口说话 / 配音路线」四大候选方案（请您试听拍板！）

您发来的爆款视频里其实包含**完全不同的萌娃开口程度**。我们制作了 **`试听片2_果果四大开口配音路线对比试听(V1至V4).mp4`**，把 4 条路线放在一起供您耳朵盲测拍板：

1. **路线 `V1`【纯 9 月龄零台词 · 真婴儿原声派】（对标：多米记录）**
   - **做法**：果果全程 **0 句人类语言**，100% 用上面的 `S01–S18` 真婴儿音效 + 底部 `果果内心：...` 字幕。
   - **优劣势**：最自然真实、零 AI 童声违和感；但少了像“妈妈抱抱”那一嗓子直接喊出来的听觉催泪钩子。
2. **路线 `V2`【10–12 月龄“半开口萌宝” · 90%真婴儿原声 + 高潮蹦 2～4 字气声叠词】（对标：10.9万赞 `@仲颗小石榴`）⭐ 制片重点推荐**
   - **做法**：90% 镜头依然用 `S01–S18` 真婴儿原声，只在全片最戳心/最反转的那 **1 个特写镜头**，蹦出刚学说话的 2～4 字超软糯叠词（如 **`“妈妈抱抱…”`**、**`“要妈妈…”`**、**`“我的！”`**），并对这一镜做专门口型同步！
   - **包含样本**：`V2A`（`@仲颗小石榴` 原片剥离纯独白参考）与 `V2B`（本地零底噪合成叠词参考）。
3. **路线 `V3`【1.5 岁“奶凶护妈小话痨” · 短促有力奶音短句派】（对标：338%转发比 `是抱抱乐呀`）**
   - **做法**：在抢妈妈/怼老爸高潮段直接开口连珠炮说 2～4 字短句（`“爸爸走开！不许抱！是我妈妈！我的！”`）。
   - **包含样本**：`V3A`（已将原片爸爸插话剥离，提取出 **5.3 秒 100% 纯独白声纹母带**，可直接喂入豆包声音复刻 2.0 / MiniMax 声音克隆 / 本地 `audio_reference` 复刻同款奶音并驱动对口型！）与 `V3B`（本地合成短句参考）。
4. **路线 `V4`【2.5 岁流利长句童声派】（对标：想想想啥呢Zzz，仅作年龄段对比参考）**

---

## 四、外部可免费补充的商业安全婴儿原声音效站与检索词清单（真实可查）
后续如特定剧本需要额外特殊生理声（如打嗝、打喷嚏、拍水花），可直接在以下真实音源库检索无版权干声：
- **剪映内置音效库**（商业发布最稳妥）：直接搜索关键词 `婴儿咯咯笑`、`宝宝哼唧`、`婴儿呀呀学语`、`宝宝打哈欠`、`婴儿委屈哭`。
- **站长素材婴儿音效专区（`sc.chinaz.com/tag_yinxiao/yinger.html`）**：实测收录有 `活泼可爱的婴儿笑声（00:05）`、`婴儿咯咯笑声（00:02）`、`婴儿牙牙学语音效（00:19）`、`尽力做事的婴儿音效（00:50）`、`婴儿醒来的声音（00:20）` 等细分单条 WAV/MP3。
- **Pixabay Sound Effects / Freesound（CC0 免版税原声库）**：英文检索词 `baby giggle`、`infant coo`、`baby babble`、`baby whimper`、`baby sneeze` 质量最高、无背景配乐污染。
"""

for p in [os.path.join(OUT_ROOT, "果果3.0_音效配音库选型清单与口型同步手册.md"), "/workspace/deliverables/果果3.0_音效配音库选型清单与口型同步手册.md"]:
    with open(p, "w", encoding="utf-8") as f:
        f.write(md_doc)

doc = Document()
style = doc.styles["Normal"]
style.font.name = "DejaVu Sans"
style.font.size = Pt(10.5)
t = doc.add_heading("《和果果长大的日子》果果 3.0 音效配音库选型与口型同步手册", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
for block in md_doc.strip().split("\n\n"):
    lines = block.strip().split("\n")
    if lines[0].startswith("## "):
        doc.add_heading(lines[0][3:].strip(), level=1)
        for ln in lines[1:]:
            doc.add_paragraph(ln)
    elif lines[0].startswith("# ") or lines[0] == "---":
        continue
    else:
        for ln in lines:
            doc.add_paragraph(ln)
for p in [os.path.join(OUT_ROOT, "果果3.0_音效配音库选型清单与口型同步手册.docx"), "/workspace/deliverables/果果3.0_音效配音库选型清单与口型同步手册.docx"]:
    doc.save(p)

zip_p = "/workspace/deliverables/和果果长大的日子_果果音效与四大配音路线试听选型包.zip"
with zipfile.ZipFile(zip_p, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(OUT_ROOT):
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, "/workspace/deliverables")
            zf.write(fp, arcname=rel)
print("All polished & repacked:", zip_p, f"({os.path.getsize(zip_p)/1024/1024:.2f} MB)")
