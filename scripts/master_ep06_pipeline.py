import os, sys, json, wave, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
KF = "/workspace/ep06/keyframes"
CLIPS = "/workspace/ep06/clips"
AUDIO_DIR = "/workspace/ep06/audio"
DELIV_DIR = "/workspace/deliverables/guoguo_ep06"
os.makedirs(DELIV_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. Regenerate 3 Titled Covers with NotoSansCJK-Bold.ttc
# ---------------------------------------------------------
def draw_stroked_text(base_rgba, pos, text, font, fill, stroke_fill, stroke_width=8, shadow_offset=(0, 6)):
    x, y = pos
    shadow_layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    sd.text((x + shadow_offset[0], y + shadow_offset[1]), text, font=font, fill=(35, 18, 8, 150), stroke_width=stroke_width, stroke_fill=(35, 18, 8, 150))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=6))
    out = Image.alpha_composite(base_rgba, shadow_layer)
    d = ImageDraw.Draw(out)
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return out

c16_pure = Image.open(os.path.join(DELIV_DIR, "EP06_封面_横版16x9_纯净版.png")).convert("RGBA")
grad16 = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
gd = ImageDraw.Draw(grad16)
for y in range(720, 1080):
    alpha = int(135 * ((y - 720) / 360.0) ** 1.4)
    gd.line([(0, y), (1920, y)], fill=(28, 16, 8, alpha))

c16 = Image.alpha_composite(c16_pure, grad16)
f_tag16 = ImageFont.truetype(FONT_BOLD, 44)
f_main16 = ImageFont.truetype(FONT_BOLD, 88)
d_tmp = ImageDraw.Draw(c16)
tag_txt = "和果果长大的日子 · EP06"
main_txt = "下班开门的“第一顺位”之争！"
c16 = draw_stroked_text(c16, ((1920 - d_tmp.textlength(tag_txt, font=f_tag16)) / 2, 835), tag_txt, f_tag16, (255, 245, 214, 255), (72, 38, 14, 255), stroke_width=6)
c16 = draw_stroked_text(c16, ((1920 - d_tmp.textlength(main_txt, font=f_main16)) / 2, 905), main_txt, f_main16, (255, 255, 255, 255), (78, 36, 12, 255), stroke_width=10)
c16.convert("RGB").save(os.path.join(DELIV_DIR, "EP06_封面_横版16x9_带标题版.png"))

cmeme = Image.open(os.path.join(KF, "kf_ep06_s8_palm_mouth_push_last.png")).resize((1920, 1080), Image.Resampling.LANCZOS).convert("RGBA")
cmeme = Image.alpha_composite(cmeme, grad16)
f_meme_top = ImageFont.truetype(FONT_BOLD, 50)
f_meme_main = ImageFont.truetype(FONT_BOLD, 86)
m_top = "老爸凑过来讨抱抱？果果一巴掌糊嘴："
m_main = "“达咩！本宝宝只给妈妈抱！”"
cmeme = draw_stroked_text(cmeme, ((1920 - d_tmp.textlength(m_top, font=f_meme_top)) / 2, 830), m_top, f_meme_top, (255, 243, 209, 255), (68, 34, 12, 255), stroke_width=7)
cmeme = draw_stroked_text(cmeme, ((1920 - d_tmp.textlength(m_main, font=f_meme_main)) / 2, 902), m_main, f_meme_main, (255, 224, 102, 255), (76, 30, 10, 255), stroke_width=10)
cmeme.convert("RGB").save(os.path.join(DELIV_DIR, "EP06_封面_横版16x9_2.0表情包特写版.png"))

c34_pure = Image.open(os.path.join(DELIV_DIR, "EP06_封面_竖版3x4_纯净版.png")).convert("RGBA")
grad34 = Image.new("RGBA", (1080, 1440), (0, 0, 0, 0))
gd34 = ImageDraw.Draw(grad34)
for y in range(0, 360):
    alpha = int(95 * (1.0 - y / 360.0) ** 1.5)
    gd34.line([(0, y), (1080, y)], fill=(45, 25, 10, alpha))
c34 = Image.alpha_composite(c34_pure, grad34)
f_tag34 = ImageFont.truetype(FONT_BOLD, 40)
f_main34 = ImageFont.truetype(FONT_BOLD, 74)
t34 = "和果果长大的日子 · EP06"
m34_1 = "下班开门第一顺位之争"
m34_2 = "老爸心碎一地！"
c34 = draw_stroked_text(c34, ((1080 - d_tmp.textlength(t34, font=f_tag34)) / 2, 62), t34, f_tag34, (255, 245, 214, 255), (72, 38, 14, 255), stroke_width=6)
c34 = draw_stroked_text(c34, ((1080 - d_tmp.textlength(m34_1, font=f_main34)) / 2, 125), m34_1, f_main34, (255, 255, 255, 255), (78, 36, 12, 255), stroke_width=9)
c34 = draw_stroked_text(c34, ((1080 - d_tmp.textlength(m34_2, font=f_main34)) / 2, 218), m34_2, f_main34, (255, 224, 102, 255), (78, 36, 12, 255), stroke_width=9)
c34.convert("RGB").save(os.path.join(DELIV_DIR, "EP06_封面_竖版3x4_带标题版.png"))
print("Updated 3 titled covers with NotoSansCJK-Bold!")

# ---------------------------------------------------------
# 2. Define 12-Shot Edit Decision List (30fps exact frame counts)
# ---------------------------------------------------------
# (id, src_mp4, start_s, dur_s, orig_vol, sub_type, sub_rel_start, sub_rel_end, sub_text)
EDL = [
    ("s01", "s01.mp4", 0.00, 3.80, 1.05, "parent", 0.18, 3.55, "儿子！快看谁下班回来啦？"),
    ("s02", "s02.mp4", 0.00, 2.90, 0.35, "os",     0.15, 2.75, "果果内心：哇！救命恩人终于下班啦！"),
    ("s03", "s03.mp4", 0.25, 4.40, 1.12, "parent", 0.30, 4.15, "哎哟，这么想爸爸呀？快让爸爸抱抱！"),
    ("s04", "s04.mp4", 0.10, 2.90, 0.45, "os",     0.15, 2.75, "果果内心：……麻烦让一让，你挡着我找妈妈了。"),
    ("s05", "s05.mp4", 0.00, 3.80, 0.88, "os",     0.20, 3.65, "果果内心：丝滑过弯！精准入库妈妈怀里～"),
    ("s06", "s06.mp4", 0.00, 4.40, 1.08, "parent", 0.65, 4.00, "自作多情了吧？人家接的是我！"),
    ("s07", "s07.mp4", 0.35, 3.50, 1.10, "parent", 0.35, 3.20, "明明是我先开的门，抱一下总行吧？"),
    ("s08", "s08.mp4", 0.00, 2.90, 0.85, "os",     0.15, 2.75, "果果内心：抱什么抱！胡茬扎人，莫挨本宝宝！"),
    ("s09", "s09.mp4", 0.00, 2.90, 0.85, "os",     0.15, 2.75, "果果内心：下班开门工具人，请保持安全距离！"),
    ("s10", "s10.mp4", 0.15, 4.30, 1.15, "parent", 0.25, 3.95, "哎，终究是错付了，爸爸心碎一地咯。"),
    ("s11", "s11.mp4", 0.00, 3.50, 0.65, "os",     0.15, 3.35, "果果内心：好啦好啦～拍拍头，明天继续给我开门哦！"),
    ("s12", "s12.mp4", 0.00, 5.40, 1.05, "parent", 1.15, 4.05, "瞧把你美的，拍两下就哄好啦？"),
]

# Compute exact frame-locked timeline (30 fps)
FPS = 30
timeline = []
cur_frames = 0
for sid, mp4, st, dur, vol, stype, s_in, s_out, stxt in EDL:
    n_frames = int(round(dur * FPS))
    real_dur = n_frames / FPS
    t0 = cur_frames / FPS
    t1 = (cur_frames + n_frames) / FPS
    timeline.append({
        "id": sid, "mp4": os.path.join(CLIPS, mp4),
        "ss": st, "frames": n_frames, "dur": real_dur,
        "t0": t0, "t1": t1, "vol": vol,
        "sub_type": stype, "sub_t0": t0 + s_in, "sub_t1": t0 + min(s_out, real_dur - 0.08),
        "sub_text": stxt,
    })
    cur_frames += n_frames

TOTAL_FRAMES = cur_frames
TOTAL_DUR = TOTAL_FRAMES / FPS
print(f"Total Master Timeline: {TOTAL_FRAMES} frames = {TOTAL_DUR:.3f}s")
for item in timeline:
    print(f"  {item['id']}: {item['t0']:5.2f}s -> {item['t1']:5.2f}s ({item['dur']:.2f}s) | {item['sub_text']}")

# ---------------------------------------------------------
# 3. Render Bottom 22% Vignette + Transparent Subtitle PNGs
# ---------------------------------------------------------
SUB_DIR = "/workspace/ep06/subs"
os.makedirs(SUB_DIR, exist_ok=True)

vig_path = "/workspace/ep06/bottom_vignette_1080p.png"
vig = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
start_y = int(1080 * 0.78)
for y in range(start_y, 1080):
    p = (y - start_y) / (1080 - start_y)
    alpha = int(96 * (p ** 1.45))
    vd.line([(0, y), (1920, y)], fill=(18, 12, 8, alpha))
vig.save(vig_path)

font_parent = ImageFont.truetype(FONT_BOLD, 42)
font_os = ImageFont.truetype(FONT_BOLD, 39)

for idx, item in enumerate(timeline):
    canvas = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    fn = font_parent if item["sub_type"] == "parent" else font_os
    fill_col = (255, 255, 255, 255) if item["sub_type"] == "parent" else (255, 243, 209, 255)
    stroke_col = (36, 22, 12, 235)
    d = ImageDraw.Draw(canvas)
    tw = d.textlength(item["sub_text"], font=fn)
    x = (1920 - tw) / 2
    y = 978 if item["sub_type"] == "parent" else 980
    canvas = draw_stroked_text(canvas, (x, y), item["sub_text"], fn, fill_col, stroke_col, stroke_width=5, shadow_offset=(0, 3))
    sp = os.path.join(SUB_DIR, f"sub_{idx:02d}.png")
    canvas.save(sp)
    item["sub_png"] = sp

# ---------------------------------------------------------
# 4. Trim Each Video Segment Cleanly to Exact Frame Count
# ---------------------------------------------------------
SEG_DIR = "/workspace/ep06/segs"
os.makedirs(SEG_DIR, exist_ok=True)
concat_list_path = "/workspace/ep06/concat_segs.txt"

with open(concat_list_path, "w") as cf:
    for idx, item in enumerate(timeline):
        seg_mp4 = os.path.join(SEG_DIR, f"seg_{idx:02d}.mp4")
        # Burn subtle bottom vignette + timed subtitle onto each segment cleanly
        rel_in = item["sub_t0"] - item["t0"]
        rel_out = item["sub_t1"] - item["t0"]
        fc = (
            f"[0:v]trim=start={item['ss']:.4f}:duration={item['dur']+0.1:.4f},setpts=PTS-STARTPTS,"
            f"fps=30,scale=1920:1080:flags=lanczos,setsar=1[v0];"
            f"[v0][1:v]overlay=0:0[v1];"
            f"[v1][2:v]overlay=0:0:enable='between(t,{rel_in:.3f},{rel_out:.3f})'[vout]"
        )
        subprocess.run([
            "ffmpeg", "-y",
            "-i", item["mp4"],
            "-i", vig_path,
            "-i", item["sub_png"],
            "-filter_complex", fc,
            "-map", "[vout]",
            "-frames:v", str(item["frames"]),
            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p",
            "-an", seg_mp4
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cf.write(f"file '{seg_mp4}'\n")

video_silent_mp4 = "/workspace/ep06/video_master_silent.mp4"
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list_path,
    "-c", "copy", video_silent_mp4
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("Assembled frame-accurate 1080p30 video track!")

# ---------------------------------------------------------
# 5. Multi-Track 48kHz Stereo Sound Design + BGM Silence Drops
# ---------------------------------------------------------
SR = 48000
N_SAMPLES = int(round(TOTAL_DUR * SR))

def load_wav_stereo(path, start_s=0.0, dur_s=None):
    tmp = "/tmp/tmp_load_48k.wav"
    cmd = ["ffmpeg", "-y"]
    if start_s > 0:
        cmd += ["-ss", f"{start_s:.4f}"]
    cmd += ["-i", path]
    if dur_s is not None:
        cmd += ["-t", f"{dur_s:.4f}"]
    cmd += ["-af", "highpass=f=75", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", tmp]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(tmp, "rb") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return raw.reshape(-1, 2)

def load_music_stereo(path):
    tmp = "/tmp/tmp_bgm_48k.wav"
    subprocess.run(["ffmpeg", "-y", "-i", path, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", tmp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with wave.open(tmp, "rb") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return raw.reshape(-1, 2)

def place_audio(bus, clip, t_sec, gain=1.0, fade_ms=25):
    idx0 = int(round(t_sec * SR))
    if idx0 >= len(bus) or len(clip) == 0:
        return
    c = clip.copy() * gain
    nf = min(int(SR * fade_ms / 1000.0), len(c) // 4)
    if nf > 1:
        ramp = np.linspace(0.0, 1.0, nf, dtype=np.float32)[:, None]
        c[:nf] *= ramp
        c[-nf:] *= ramp[::-1]
    idx1 = min(len(bus), idx0 + len(c))
    if idx0 < 0:
        c = c[-idx0:]
        idx0 = 0
        idx1 = min(len(bus), len(c))
    bus[idx0:idx1] += c[:idx1 - idx0]

# A. Dialogue + Original Sync Bed
vox_bus = np.zeros((N_SAMPLES, 2), dtype=np.float32)
for item in timeline:
    seg_audio = load_wav_stereo(item["mp4"], start_s=item["ss"], dur_s=item["dur"])
    place_audio(vox_bus, seg_audio, item["t0"], gain=item["vol"], fade_ms=30)

# B. Effort-Matched Baby Voice Pack + Custom Tactile Foley
sfx_bus = np.zeros((N_SAMPLES, 2), dtype=np.float32)
BVP = "/workspace/deliverables/guoguo_ep01_v4/guoguo_baby_voice_pack"
EP05_A = "/workspace/ep05/audio"
EP01_A = "/workspace/ep01_v4/audio"

t_map = {it["id"]: it["t0"] for it in timeline}

cues = [
    # S01: Door click open
    (os.path.join(AUDIO_DIR, "sfx_door_open_click.wav"), t_map["s01"] + 0.04, 0.50, None),
    # S02: Excited baby "ah-oh!"
    (os.path.join(BVP, "01_果果_呆萌吃惊_啊噢声.wav"), t_map["s02"] + 0.25, 0.55, 1.8),
    # S04: Mischievous side-eye pluck right inside BGM silence drop #1!
    (os.path.join(EP01_A, "side_eye_pluck.wav"), t_map["s04"] + 0.72, 0.62, 1.5),
    # S05: Baby crawl pats + swerve pluck
    (os.path.join(AUDIO_DIR, "sfx_baby_crawl_pats.wav"), t_map["s05"] + 0.12, 0.50, 2.2),
    (os.path.join(AUDIO_DIR, "sfx_swerve_pluck.wav"), t_map["s05"] + 1.55, 0.58, 1.5),
    # S06: Cheek smoosh against Mom + sweet soft giggle
    (os.path.join(EP05_A, "sfx_fleshy_cheek_smoosh.wav"), t_map["s06"] + 0.15, 0.45, 1.2),
    (os.path.join(BVP, "10_果果_妈妈怀里撒娇_软糯轻笑.wav"), t_map["s06"] + 3.45, 0.42, 0.9),
    # S07: Unimpressed side-eye nasal "hmph"
    (os.path.join(BVP, "07_果果_斜眼抓包_怀疑鼻音哼.wav"), t_map["s07"] + 2.65, 0.45, 0.8),
    # S08: Fleshy palm-on-mouth squish + grumpy bass sting + effort baby sound inside BGM silence drop #2!
    (os.path.join(EP05_A, "sfx_fleshy_cheek_smoosh.wav"), t_map["s08"] + 0.18, 0.72, 1.2),
    (os.path.join(EP05_A, "sfx_grumpy_bass_sting.wav"), t_map["s08"] + 0.22, 0.52, 1.4),
    (os.path.join(BVP, "08_果果_小肉掌糊脸_得意奶音.wav"), t_map["s08"] + 1.05, 0.50, 1.5),
    # S09: Cute grumpy "hmph!" on 5-fingered STOP palm
    (os.path.join(BVP, "03_果果_鼓腮嘟嘴_奶凶嗯声A.wav"), t_map["s09"] + 0.45, 0.52, 1.4),
    # S11: Sweet pat-pat on Dad's hair + warm healing chime
    (os.path.join(AUDIO_DIR, "sfx_hair_pat_double.wav"), t_map["s11"] + 0.82, 0.78, 1.5),
    (os.path.join(EP01_A, "sparkle_chime.wav"), t_map["s11"] + 1.45, 0.36, 1.8),
    # S12: Silver-bell baby giggle in warm finale
    (os.path.join(BVP, "09_果果_秒变小甜豆_银铃咯咯笑.wav"), t_map["s12"] + 3.95, 0.45, 1.35),
]

for path, ts, gain, max_d in cues:
    if os.path.exists(path):
        clip = load_wav_stereo(path, start_s=0.0, dur_s=max_d)
        place_audio(sfx_bus, clip, ts, gain=gain, fade_ms=20)
    else:
        print("WARNING missing cue:", path)

# C. Warm Fingerstyle Acoustic Guitar BGM with Seamless Crossfade + 2 Dramatic Silence Drops
bgm_raw = load_music_stereo(os.path.join(AUDIO_DIR, "ep06_bgm_guitar.wav"))
# Extend cleanly with a 1.5s equal-power crossfade from 4.0s..28.0s of bgm_raw
xf = int(1.5 * SR)
part1 = bgm_raw[:int(28.5 * SR)]
part2 = bgm_raw[int(4.0 * SR):]
bgm_ext = np.zeros((N_SAMPLES + SR * 2, 2), dtype=np.float32)
bgm_ext[:len(part1)] = part1
p2_start = len(part1) - xf
fade_out = np.cos(np.linspace(0, np.pi / 2, xf, dtype=np.float32))[:, None]
fade_in = np.sin(np.linspace(0, np.pi / 2, xf, dtype=np.float32))[:, None]
bgm_ext[p2_start:p2_start + xf] = bgm_ext[p2_start:p2_start + xf] * fade_out + part2[:xf] * fade_in
rem = min(len(bgm_ext) - (p2_start + xf), len(part2) - xf)
bgm_ext[p2_start + xf:p2_start + xf + rem] = part2[xf:xf + rem]
bgm_track = bgm_ext[:N_SAMPLES]

# Build dynamic envelope: base 0.24 during quiet visual beats, ducked to 0.11 during parent dialogue,
# lifted to 0.30 in final 1.35s warm guitar tail, and 0.00 during the 2 BGM silence drops!
env = np.ones(N_SAMPLES, dtype=np.float32) * 0.23

# Parent dialogue ducking windows
for item in timeline:
    if item["sub_type"] == "parent":
        i0 = max(0, int((item["sub_t0"] - 0.12) * SR))
        i1 = min(N_SAMPLES, int((item["sub_t1"] + 0.15) * SR))
        env[i0:i1] = 0.105

# BGM Silence Drop #1: S04 105mm Eye Macro (t0 + 0.05s -> t0 + 1.75s)
d1_0 = int((t_map["s04"] + 0.05) * SR)
d1_1 = int((t_map["s04"] + 1.75) * SR)
env[d1_0:d1_1] = 0.0

# BGM Silence Drop #2: S08 Palm-on-Mouth Squish (t0 + 0.02s -> t0 + 1.85s)
d2_0 = int((t_map["s08"] + 0.02) * SR)
d2_1 = int((t_map["s08"] + 1.85) * SR)
env[d2_0:d2_1] = 0.0

# Warm musical outro swell in final 1.35s of S12, followed by smooth 0.55s audio fade-out
tail_0 = int((TOTAL_DUR - 1.45) * SR)
tail_fade = int((TOTAL_DUR - 0.55) * SR)
env[tail_0:tail_fade] = 0.28
env[tail_fade:] = np.linspace(0.28, 0.0, N_SAMPLES - tail_fade, dtype=np.float32)

# Smooth envelope transitions (45ms moving average) so drops & ducks never click
kernel_len = int(0.045 * SR)
kernel = np.ones(kernel_len, dtype=np.float32) / kernel_len
env_smooth = np.convolve(env, kernel, mode="same")
# Re-enforce pure zero at final sample
env_smooth[-int(0.03 * SR):] *= np.linspace(1.0, 0.0, int(0.03 * SR), dtype=np.float32)

bgm_track *= env_smooth[:, None]

# Combine buses & export float WAV for calibrated true-peak mastering
mix = vox_bus + sfx_bus + bgm_track
raw_mix_wav = "/workspace/ep06/audio/raw_mix_ep06.wav"
mix_clip = np.clip(mix, -0.99, 0.99)
with wave.open(raw_mix_wav, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((mix_clip * 32767.0).astype(np.int16).tobytes())

# Two-pass calibrated oversampled brickwall limiter targeting -11.8 LUFS & True Peak <= -1.0 dBTP
def measure_lufs_tp(media_path):
    p = subprocess.run(
        ["ffmpeg", "-nostats", "-i", media_path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    I_val, TP_val = None, None
    for line in p.stderr.splitlines():
        s = line.strip()
        if s.startswith("I:") and "LUFS" in s:
            I_val = float(s.split()[1])
        elif s.startswith("Peak:") and "dBFS" in s:
            TP_val = float(s.split()[1])
    return I_val, TP_val

i_raw, tp_raw = measure_lufs_tp(raw_mix_wav)
print(f"Raw mix loudness: I={i_raw} LUFS, TP={tp_raw} dBTP")

target_lufs = -11.8
gain_db = target_lufs - i_raw
master_wav = "/workspace/ep06/audio/master_ep06_final.wav"

for attempt in range(4):
    af = f"volume={gain_db:.2f}dB,aresample=192000,alimiter=limit=0.75:attack=3:release=45:level=disabled,aresample=48000"
    subprocess.run(["ffmpeg", "-y", "-i", raw_mix_wav, "-af", af, "-c:a", "pcm_s16le", master_wav],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    i_m, tp_m = measure_lufs_tp(master_wav)
    print(f"Pass {attempt+1} (gain={gain_db:.2f}dB): I={i_m} LUFS, TP={tp_m} dBTP")
    if abs(i_m - target_lufs) <= 0.35:
        break
    gain_db += (target_lufs - i_m) * 0.85

# ---------------------------------------------------------
# 6. Mux Final 1080p30 MP4 Deliverable & Run Full Technical QC
# ---------------------------------------------------------
final_mp4 = os.path.join(DELIV_DIR, "和果果长大的日子_EP06_下班开门的第一顺位之争.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-i", video_silent_mp4,
    "-i", master_wav,
    "-c:v", "copy",
    "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
    "-movflags", "+faststart",
    "-shortest",
    final_mp4
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

i_mp4, tp_mp4 = measure_lufs_tp(final_mp4)
bd = subprocess.run(
    ["ffmpeg", "-i", final_mp4, "-vf", "blackdetect=d=0.05:pix_th=0.10", "-an", "-f", "null", "-"],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
)
black_lines = [ln for ln in bd.stderr.splitlines() if "black_start" in ln]
probe_out = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_name,width,height,r_frame_rate",
    "-of", "json", final_mp4
]).decode())
print(f"FINAL MP4 QC: I={i_mp4} LUFS | TP={tp_mp4} dBTP | black_events={len(black_lines)} | info={probe_out['format']}")

# Build <5MB QC proxy + 16-frame proof sheet for view_file audit
qc_proxy = "/workspace/ep06/qc_ep06_master_proxy.mp4"
subprocess.run([
    "ffmpeg", "-y", "-i", final_mp4,
    "-vf", "scale=854:480", "-c:v", "libx264", "-preset", "fast", "-crf", "26",
    "-c:a", "aac", "-b:a", "128k", qc_proxy
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("QC proxy size:", os.path.getsize(qc_proxy))

# 16-frame proof sheet (4x4 grid across timeline)
sheet = Image.new("RGB", (1920, 1080), (20, 20, 20))
for k in range(16):
    ts = min(TOTAL_DUR - 0.15, (k + 0.5) * (TOTAL_DUR / 16.0))
    fp = f"/tmp/ep06_pf_{k:02d}.jpg"
    subprocess.run(["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", final_mp4, "-frames:v", "1", "-q:v", "2", fp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(fp).resize((480, 270), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, 110, 34], fill=(0, 0, 0))
    d.text((12, 9), f"{ts:04.1f}s", fill=(255, 240, 180))
    sheet.paste(im, ((k % 4) * 480, (k // 4) * 270))
sheet_path = "/workspace/ep06/ep06_16frame_proofsheet.jpg"
sheet.save(sheet_path, quality=92)
print("Saved 16-frame proof sheet:", sheet_path)
