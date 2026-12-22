import os, wave, shutil, zipfile, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ART = "/workspace/.gemini/jetski/artifacts/v1_default_sobi_agent_cli_eac93642-1e1f-4112-a918-d98a5c45c00c/tool_outputs"
BVP = "/workspace/deliverables/guoguo_ep01_v4/guoguo_baby_voice_pack"
EXPR_DIR = "/workspace/deliverables/guoguo_expression_bible"
OUT_ROOT = "/workspace/deliverables/guoguo_voice_sfx_library"
SFX_OUT = os.path.join(OUT_ROOT, "01_果果八大情绪精选真婴儿音效库_18条WAV")
VOX_OUT = os.path.join(OUT_ROOT, "02_果果四大开口配音路线候选样音_6条WAV")
os.makedirs(SFX_OUT, exist_ok=True)
os.makedirs(VOX_OUT, exist_ok=True)

SR = 48000
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SC_IDX = 2

def extract_clean_wav(src_path, dst_path, start_s=0.0, dur_s=None, af_extra=None, target_peak=0.72):
    cmd = ["ffmpeg", "-y"]
    if start_s > 0:
        cmd += ["-ss", f"{start_s:.3f}"]
    cmd += ["-i", src_path]
    if dur_s is not None:
        cmd += ["-t", f"{dur_s:.3f}"]
    af = "highpass=f=130,lowpass=f=9200,afftdn=nf=-24"
    if af_extra:
        af = af_extra + "," + af
    tmp = "/tmp/tmp_clean_extract.wav"
    cmd += ["-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", tmp]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(tmp, "rb") as wf:
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768.0
    # Smooth 25ms cosine fade-in/out & peak normalize
    nf = min(int(0.025 * SR), len(pcm) // 4)
    if nf > 1:
        ramp = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, nf, dtype=np.float32)))[:, None]
        pcm[:nf] *= ramp
        pcm[-nf:] *= ramp[::-1]
    pk = float(np.max(np.abs(pcm)))
    if pk > 1e-4:
        pcm = pcm * (target_peak / pk)
    pcm = np.clip(pcm, -0.95, 0.95)
    with wave.open(dst_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((pcm * 32767.0).astype(np.int16).tobytes())
    return len(pcm) / float(SR)

# Synthesize gentle bashful baby chuckle from soft giggle (pitched & softened cleanly) for 05_害羞
shy_src = os.path.join(BVP, "10_果果_妈妈怀里撒娇_软糯轻笑.wav")

# 1. Build 18 Curated Emotion-Mapped Infant Sound Effects
sfx_specs = [
    # (code, filename, src, start_s, dur_s, af_extra, expr_img, title, desc)
    ("S01", "S01_开心_魔性连串银铃大笑(多米6939赞原声).wav", "/workspace/userdata/video(12).mp4", 14.55, 2.95, None,
     "01_开心_月牙笑眼狂喜_标准参考图.png", "S01｜开心：魔性连串银铃大笑", "来源：多米记录6939赞零配乐原声｜适配：大笑高潮/逗乐收尾"),
    ("S02", "S02_开心_清脆咯咯甜笑(经典母带).wav", os.path.join(BVP, "09_果果_秒变小甜豆_银铃咯咯笑.wav"), 0.0, 2.20, None,
     "01B_开心_亮眼露龈甜笑_标准参考图.png", "S02｜开心：清脆咯咯甜笑", "来源：果果V4标准真奶音库｜适配：看到妈妈/惊喜开心"),
    ("S03", "S03_开心_怀里软糯轻笑(短促甜豆音).wav", os.path.join(BVP, "10_果果_妈妈怀里撒娇_软糯轻笑.wav"), 0.0, None, None,
     "01_开心_月牙笑眼狂喜_标准参考图.png", "S03｜开心：怀里软糯短促轻笑", "来源：果果V4标准真奶音库｜适配：贴脸微甜反应"),

    ("S04", "S04_委屈_扁嘴忍哭前抽鼻子轻哼(打针反差同款).wav", "/workspace/userdata/video(14).mp4", 15.85, 0.90, None,
     "02_委屈_八字眉蓄泪忍哭_标准参考图.png", "S04｜委屈：忍哭前短促抽泣声", "来源：多米打针反差爆款｜适配：八字眉蓄泪瘪嘴瞬间"),
    ("S05", "S05_委屈_埋妈妈肩头委屈奶哭抽噎.wav", "/workspace/userdata/video(14).mp4", 21.15, 2.55, None,
     "02_委屈_八字眉蓄泪忍哭_标准参考图.png", "S05｜委屈：埋肩委屈奶哭抽噎", "来源：多米打针反差爆款｜适配：受委屈扑进妈妈怀里求哄"),
    ("S06", "S06_委屈_小奶猫呜咽撒娇哭声(仲颗小石榴1.9万赞).wav", "/workspace/userdata/video(17).mp4", 13.75, 2.60, "equalizer=f=420:width_type=o:width=1.5:g=-4",
     "02_委屈_八字眉蓄泪忍哭_标准参考图.png", "S06｜委屈：小奶猫呜咽哼哭", "来源：@仲颗小石榴1.9万赞同款｜适配：心碎催泪/求抱安抚"),

    ("S07", "S07_撒娇_软糯吧唧小嘴蹭脸声(零底噪贴肤音).wav", "/workspace/userdata/video(12).mp4", 2.15, 2.65, None,
     "03_撒娇_黏人揉奶膘讨抱_标准参考图.png", "S07｜撒娇：软糯吧唧小嘴蹭脸", "来源：多米6939赞零配乐原声｜适配：贴妈妈脸颊/啃脸撒娇"),
    ("S08", "S08_撒娇_仰头软糯拉长唔声(是抱抱乐呀6862转发).wav", "/workspace/userdata/video(16).mp4", 24.75, 0.72, None,
     "03_撒娇_黏人揉奶膘讨抱_标准参考图.png", "S08｜撒娇：仰头软糯“唔～”讨抱", "来源：是抱抱乐呀338%转发比零底噪原声｜适配：歪头狗狗眼求抱"),
    ("S09", "S09_撒娇_急切咿呀唤妈奶叫声(啊呀音).wav", "/workspace/userdata/video(12).mp4", 7.15, 1.85, None,
     "03B_撒娇_歪头伸手求抱_标准参考图.png", "S09｜撒娇：急切“啊呀！”唤妈声", "来源：多米6939赞零配乐原声｜适配：伸手要抱/叫醒妈妈"),

    ("S10", "S10_惊讶_呆萌瞳孔地震啊噢声.wav", os.path.join(BVP, "01_果果_呆萌吃惊_啊噢声.wav"), 0.0, None, None,
     "04_惊讶_挑眉圆眼小O嘴_标准参考图.png", "S10｜惊讶：呆萌吃惊“啊噢”声", "来源：果果V4标准真奶音库｜适配：105mm圆眼小O嘴定格"),
    ("S11", "S11_惊讶_突然惊醒呆滞小吸气音(是抱抱乐呀同款).wav", "/workspace/userdata/video(16).mp4", 6.55, 0.75, None,
     "04_惊讶_挑眉圆眼小O嘴_标准参考图.png", "S11｜惊讶：惊醒小吸气呆萌音", "来源：是抱抱乐呀爆款开场｜适配：抓包爸妈悄悄话瞬间"),

    ("S12", "S12_害羞_捧脸含蓄偷笑小奶音.wav", shy_src, 0.0, None, "rubberband=pitch=1.08:formant=preserved:tempo=0.90",
     "05_害羞_缩肩捧脸红晕偷瞄_标准参考图.png", "S12｜害羞：捧脸含蓄偷笑奶音", "来源：暖频柔化定制｜适配：被夸奖后缩肩捂脸偷瞄"),

    ("S13", "S13_奶凶_深V皱眉鼓腮奶凶嗯声.wav", os.path.join(BVP, "03_果果_鼓腮嘟嘴_奶凶嗯声A.wav"), 0.0, None, None,
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png", "S13｜奶凶：深V皱眉短促“嗯！”", "来源：果果V4标准真奶音库｜适配：五指达咩/鼓腮瞪老爸"),
    ("S14", "S14_奶凶_吃醋鼻孔喷气哼哧声(是抱抱乐呀同款).wav", "/workspace/userdata/video(16).mp4", 9.65, 1.45, None,
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png", "S14｜奶凶：鼓腮鼻孔喷气哼声", "来源：是抱抱乐呀爆款第10秒｜适配：惊讶转奶凶生气渐变"),
    ("S15", "S15_奶凶_使出吃奶劲掰手推开奶音.wav", os.path.join(BVP, "06_果果_吃奶劲掰手_使劲奶音.wav"), 0.0, None, None,
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png", "S15｜奶凶：使出吃奶劲发力音", "来源：果果V4标准真奶音库｜适配：掰老爸手/推脸肉感互动"),
    ("S16", "S16_奶凶_小肉掌糊嘴得意奶音.wav", os.path.join(BVP, "08_果果_小肉掌糊脸_得意奶音.wav"), 0.0, None, None,
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png", "S16｜奶凶：一巴掌糊嘴得意音", "来源：果果V4标准真奶音库｜适配：捂嘴/拍箱子宣示主权"),

    ("S17", "S17_迷糊_半夜闭眼拱妈妈怀里哼唧声(仲颗小石榴10.9万赞).wav", "/workspace/userdata/video(13).mp4", 0.05, 0.95, None,
     "07_迷糊困倦_闭眼贴妈拱怀_标准参考图.png", "S17｜迷糊：睡梦闭眼拱怀奶哼", "来源：@仲颗小石榴10.9万赞第0秒开场｜适配：困倦找妈贴贴"),

    ("S18", "S18_傲娇_窝妈妈怀里冲老爸斜眼冷哼(零底噪绝杀).wav", "/workspace/userdata/video(16).mp4", 25.42, 0.72, None,
     "08_傲娇得意_窝妈怀里斜眼哼_标准参考图.png", "S18｜傲娇：窝妈怀里斜眼“哼！”", "来源：是抱抱乐呀结尾零底噪绝杀｜适配：争宠获胜冲爸冷哼"),
]

sfx_manifest = []
for code, fname, src, st, du, af_ex, eimg, title, desc in sfx_specs:
    out_w = os.path.join(SFX_OUT, fname)
    real_d = extract_clean_wav(src, out_w, start_s=st, dur_s=du, af_extra=af_ex)
    sfx_manifest.append((code, out_w, real_d, eimg, title, desc))
    print(f"Prepared {code}: {real_d:.2f}s -> {fname}")

# 2. Build 6 Guoguo Vocal Route Audition WAVs (V1 -> V4)
# Create studio-clean baby-shaped milk-talk from artifact_1386 & artifact_1387
leda_raw = os.path.join(ART, "artifact_1386_audio_base64.wav")
ach_raw = os.path.join(ART, "artifact_1387_audio_base64.wav")

vox_specs = [
    # V1: Pure 9-month 0-spoken-words combo (S08 "唔～" + S18 "哼！" + S02 giggle)
    ("V1", "V1_路线A_纯9月龄0台词真婴儿原声派(多米记录模式).wav", None, 0.0, None, None,
     "03_撒娇_黏人揉奶膘讨抱_标准参考图.png",
     "路线 V1｜0台词纯真婴儿原声派（多米记录模式）",
     "特点：果果0人话台词，全靠真婴儿原声+底部内心OS字幕，100%零机械感"),

    ("V2A", "V2A_路线B原片参考_仲颗小石榴10.9万赞_半睡迷糊喊妈妈抱抱.wav", "/workspace/userdata/video(13).mp4", 7.65, 1.35, None,
     "07_迷糊困倦_闭眼贴妈拱怀_标准参考图.png",
     "路线 V2-A（原片参考）｜10.9万赞@仲颗小石榴：迷糊蹦词“妈妈抱抱”",
     "特点：平时用真婴儿原声，仅在最戳心1秒蹦出2-4字气声叠词，催泪杀伤力极强"),

    ("V2B", "V2B_路线B自研纯净母带_1岁软糯气声叠词_妈妈抱抱(可对口型).wav", leda_raw, 0.0, 4.35,
     "rubberband=pitch=1.26:formant=shifted:tempo=0.95",
     "03_撒娇_黏人揉奶膘讨抱_标准参考图.png",
     "路线 V2-B（自研零底噪母带）｜1岁软糯气声叠词：“妈妈抱抱～”",
     "特点：100%零背景音乐纯净干声，可定制任意叠词并直接驱动帧级口型同步！"),

    ("V3A", "V3A_路线C原片参考_是抱抱乐呀338%转发_奶凶护妈短句_爸爸走开我的.wav", "/workspace/userdata/video(16).mp4", 16.00, 6.25, None,
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png",
     "路线 V3-A（原片参考）｜338%转发比是抱抱乐呀：“爸爸走开！我的！”",
     "特点：1.5岁奶凶小话痨连怼老爸（“爸爸走开！不许抱！是我妈妈！我的！”），戏剧冲突极强"),

    ("V3B", "V3B_路线C自研纯净母带_1.5岁奶凶护妈短句_爸爸走开我的哼(可对口型).wav", ach_raw, 0.0, 6.50,
     "rubberband=pitch=1.30:formant=shifted:tempo=1.02",
     "06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png",
     "路线 V3-B（自研零底噪母带）｜1.5岁奶凶短句：“妈妈抱…爸爸走开！我的！哼！”",
     "特点：100%零底噪高戏感纯净干声，重音顿挫鲜明，专供重要对白口型同步！"),

    ("V4", "V4_路线D对比参考_想想想啥呢Zzz_2.5岁流利童声长句.wav", "/workspace/userdata/video(11).mp4", 0.00, 2.55, None,
     "08_傲娇得意_窝妈怀里斜眼哼_标准参考图.png",
     "路线 V4（对比参考）｜想想想啥呢Zzz：2.5岁流利长句童声",
     "特点：完整长句台词（“不给我吃糖，我要离家出走！”），适合大童段子剧"),
]

# Build V1 composite WAV first (S08 + S18 + S02 with tiny natural pauses)
v1_path = os.path.join(VOX_OUT, vox_specs[0][1])
parts_v1 = []
for p_w in [os.path.join(SFX_OUT, "S08_撒娇_仰头软糯拉长唔声(是抱抱乐呀6862转发).wav"),
            os.path.join(SFX_OUT, "S18_傲娇_窝妈妈怀里冲老爸斜眼冷哼(零底噪绝杀).wav"),
            os.path.join(SFX_OUT, "S02_开心_清脆咯咯甜笑(经典母带).wav")]:
    with wave.open(p_w, "rb") as wf:
        arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
    parts_v1.append(arr)
    parts_v1.append(np.zeros(int(0.28 * SR) * 2, dtype=np.int16))
v1_cat = np.concatenate(parts_v1[:-1])
with wave.open(v1_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(v1_cat.tobytes())

vox_manifest = []
for code, fname, src, st, du, af_ex, eimg, title, desc in vox_specs:
    out_w = os.path.join(VOX_OUT, fname)
    if src is not None:
        real_d = extract_clean_wav(src, out_w, start_s=st, dur_s=du, af_extra=af_ex)
    else:
        real_d = len(v1_cat) / 2.0 / SR
    vox_manifest.append((code, out_w, real_d, eimg, title, desc))
    print(f"Prepared {code}: {real_d:.2f}s -> {fname}")

# ---------------------------------------------------------
# 3. Render 2 Playable Visual+Audio Audition Showcase Videos (1280x720 30fps)
# ---------------------------------------------------------
def build_audition_video(items, out_mp4, header_banner):
    segs = []
    f_ban = ImageFont.truetype(FONT_BOLD, 30, index=SC_IDX)
    f_tit = ImageFont.truetype(FONT_BOLD, 38, index=SC_IDX)
    f_dsc = ImageFont.truetype(FONT_REG, 24, index=SC_IDX)
    f_tip = ImageFont.truetype(FONT_BOLD, 26, index=SC_IDX)

    tmp_dir = "/tmp/aud_segs"
    os.makedirs(tmp_dir, exist_ok=True)
    concat_txt = f"/tmp/concat_{os.path.basename(out_mp4)}.txt"

    with open(concat_txt, "w") as cf:
        for i, (code, wav_p, dur_s, eimg, title, desc) in enumerate(items):
            # Pad 0.45s silence after each clip so user hears distinct separation
            seg_dur = max(1.45, dur_s + 0.45)
            canvas = Image.new("RGB", (1280, 720), (248, 243, 234))
            d = ImageDraw.Draw(canvas)
            # Top bar
            d.rectangle([0, 0, 1280, 68], fill=(46, 30, 18))
            d.text((36, 16), header_banner, font=f_ban, fill=(255, 243, 209))
            d.text((1040, 18), f"进度：{i+1} / {len(items)}", font=f_dsc, fill=(220, 198, 168))

            # Left: Guoguo 3.0 Standard Expression Portrait
            im = Image.open(os.path.join(EXPR_DIR, eimg)).resize((450, 600), Image.Resampling.LANCZOS)
            canvas.paste(im, (42, 92))

            # Right: Card with waveform visualization + metadata
            d.rounded_rectangle([524, 92, 1238, 692], radius=22, fill=(255, 255, 255), outline=(228, 214, 196), width=3)
            d.rounded_rectangle([554, 122, 710, 180], radius=12, fill=(198, 92, 42))
            d.text((578, 130), f"编号 {code}", font=f_ban, fill=(255, 255, 255))
            d.text((554, 205), title, font=f_tit, fill=(45, 28, 14))

            # Wrap desc if needed
            d.text((554, 272), desc[:30], font=f_dsc, fill=(95, 72, 52))
            if len(desc) > 30:
                d.text((554, 308), desc[30:], font=f_dsc, fill=(95, 72, 52))

            # Draw real audio waveform inside [554, 375, 1208, 565]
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

            d.text((554, 605), f"时长：{dur_s:.2f} 秒  ｜  直接回复「选 {code}」即可锁定入库", font=f_tip, fill=(168, 76, 30))

            img_p = f"{tmp_dir}/card_{code}.png"
            canvas.save(img_p)

            # Pad wav with 0.45s tail silence
            pad_wav = f"{tmp_dir}/pad_{code}.wav"
            subprocess.run([
                "ffmpeg", "-y", "-i", wav_p,
                "-af", f"apad=pad_dur=0.45,atrim=0:{seg_dur:.3f}",
                "-ar", "48000", "-ac", "2", pad_wav
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            seg_p = f"{tmp_dir}/seg_{code}.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-i", img_p,
                "-i", pad_wav,
                "-t", f"{seg_dur:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", seg_p
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            cf.write(f"file '{seg_p}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
        "-movflags", "+faststart", "-c", "copy", out_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Built audition showcase video:", out_mp4, f"({os.path.getsize(out_mp4)/1024/1024:.2f} MB)")

vid1 = os.path.join(OUT_ROOT, "试听片1_果果八大情绪18条精选真婴儿音效库试听.mp4")
vid2 = os.path.join(OUT_ROOT, "试听片2_果果四大开口配音路线对比试听(V1至V4).mp4")
build_audition_video(sfx_manifest, vid1, "果果 3.0 真婴儿生理音效库试听（共18条 · 对应八大标准微表情）")
build_audition_video(vox_manifest, vid2, "果果 3.0 四大配音路线对比试听（V1零台词 / V2叠词 / V3短句 / V4长句）")

# Also copy both showcase MP4s to top-level deliverables for 1-click preview
shutil.copy2(vid1, "/workspace/deliverables/试听片1_果果八大情绪18条精选真婴儿音效库试听.mp4")
shutil.copy2(vid2, "/workspace/deliverables/试听片2_果果四大开口配音路线对比试听(V1至V4).mp4")

# Package ZIP
zip_p = "/workspace/deliverables/和果果长大的日子_果果音效与四大配音路线试听选型包.zip"
with zipfile.ZipFile(zip_p, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(OUT_ROOT):
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, "/workspace/deliverables")
            zf.write(fp, arcname=rel)
print("Packed complete audition ZIP:", zip_p, f"({os.path.getsize(zip_p)/1024/1024:.2f} MB)")
