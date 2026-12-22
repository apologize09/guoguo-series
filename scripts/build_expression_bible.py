import os, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ART = "/workspace/.gemini/jetski/artifacts/v1_default_sobi_agent_cli_eac93642-1e1f-4112-a918-d98a5c45c00c/tool_outputs"
OUT_DIR = "/workspace/deliverables/guoguo_expression_bible"
os.makedirs(OUT_DIR, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
SC_IDX = 2

masters = [
    ("01_开心_月牙笑眼狂喜_标准参考图.png", "artifact_1360_image_base64.jpg", "01 开心（月牙狂喜）", "双眉舒展｜月牙笑眼+饱满卧蚕｜双酒窝露粉龈大笑", "95-100mm 特写｜微仰拍推进｜双手拍手扑腾"),
    ("02_委屈_八字眉蓄泪忍哭_标准参考图.png", "artifact_1354_image_base64.jpg", "02 委屈（蓄泪瘪嘴）", "高挑八字眉｜下睑蓄满晶莹泪光｜鼻尖泛红+鸭子扁嘴", "100-105mm 正面特写｜慢推静止｜小手蜷缩抓胸口"),
    ("03_撒娇_黏人揉奶膘讨抱_标准参考图.png", "artifact_1361_image_base64.jpg", "03 撒娇（贴妈讨抱）", "歪头15°｜水润半月牙狗狗眼｜单侧奶膘挤压+微嘟嘴", "90-95mm 妈妈POV俯拍｜双手抓紧妈妈毛衣领"),
    ("04_惊讶_挑眉圆眼小O嘴_标准参考图.png", "artifact_1362_image_base64.jpg", "04 惊讶（瞳孔地震）", "圆拱高挑眉｜100%圆瞪黑葡萄眼｜零笑意松弛小O嘴", "105mm 居中大特写｜配乐骤停定格｜双手微抬僵住"),
    ("05_害羞_缩肩捧脸红晕偷瞄_标准参考图.png", "artifact_1357_image_base64.jpg", "05 害羞（捧脸偷瞄）", "低头歪斜18°｜双颊耳尖蜜桃绯红｜长睫毛斜上偷瞄", "95-100mm 近景特写｜缩肩收下巴｜双小肉手捧脸颊"),
    ("06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png", "artifact_1363_image_base64.jpg", "06 奶凶（吃醋护妈）", "深V压眉+鼻梁挤褶｜包子鼓腮｜倒V撇嘴紧绷", "100-105mm 怼脸｜0.3s急推｜双小拳头攥胸前/糊脸"),
    ("07_迷糊困倦_闭眼贴妈拱怀_标准参考图.png", "artifact_1365_image_base64.jpg", "07 迷糊（奶睡依恋）", "长睫轻闭｜侧脸奶膘深陷妈妈肩窝｜小嘴放松微嘟", "95-100mm 暖光呼吸感特写｜闭眼往怀里拱+小手搭脸侧"),
    ("08_傲娇得意_窝妈怀里斜眼哼_标准参考图.png", "artifact_1366_image_base64.jpg", "08 傲娇（宣示主权）", "单眉微挑+抬下巴｜眼珠横向斜睨老爸｜单侧酒窝坏笑", "95mm 越肩近景｜窝妈妈怀里扭头斜眼轻哼"),
]

bonus = [
    ("01B_开心_亮眼露龈甜笑_标准参考图.png", "artifact_1353_image_base64.jpg"),
    ("03B_撒娇_歪头伸手求抱_标准参考图.png", "artifact_1355_image_base64.jpg"),
]

saved_imgs = []
for dst_name, src_name, title, muscle_spec, cam_spec in masters:
    im = Image.open(os.path.join(ART, src_name)).convert("RGB").resize((1080, 1440), Image.Resampling.LANCZOS)
    out_p = os.path.join(OUT_DIR, dst_name)
    im.save(out_p, format="PNG")
    saved_imgs.append((im, title, muscle_spec, cam_spec, dst_name))
    print("Saved master PNG:", dst_name)

for dst_name, src_name in bonus:
    im = Image.open(os.path.join(ART, src_name)).convert("RGB").resize((1080, 1440), Image.Resampling.LANCZOS)
    im.save(os.path.join(OUT_DIR, dst_name), format="PNG")
    print("Saved bonus PNG:", dst_name)

# ---------------------------------------------------------
# Build 4K Annotated Overview Sheet (3200 x 2360, 4 cols x 2 rows)
# ---------------------------------------------------------
W, H = 3200, 2360
board = Image.new("RGB", (W, H), (250, 246, 238))
draw = ImageDraw.Draw(board)

f_header = ImageFont.truetype(FONT_BOLD, 64, index=SC_IDX)
f_sub = ImageFont.truetype(FONT_REG, 32, index=SC_IDX)
f_card_title = ImageFont.truetype(FONT_BOLD, 38, index=SC_IDX)
f_card_spec = ImageFont.truetype(FONT_REG, 24, index=SC_IDX)

header_txt = "《和果果长大的日子》果果 3.0 八大核心情绪标准微表情母图与镜头规范总表"
sub_txt = "V4 晨光星蓝款锁定人设 · 100mm 竖版3:4高共鸣特写母本（可直接作为后续分镜首尾帧参考锚点）"
hw = draw.textlength(header_txt, font=f_header)
sw = draw.textlength(sub_txt, font=f_sub)
draw.text(((W - hw) / 2, 42), header_txt, font=f_header, fill=(52, 34, 20))
draw.text(((W - sw) / 2, 128), sub_txt, font=f_sub, fill=(120, 92, 68))

card_w, card_h = 720, 1020
img_w, img_h = 680, 906  # 3:4
margin_x = 80
gap_x = (W - 2 * margin_x - 4 * card_w) // 3
top_y = 200
gap_y = 60

for idx, (im, title, muscle_spec, cam_spec, _) in enumerate(saved_imgs):
    col = idx % 4
    row = idx // 4
    cx = margin_x + col * (card_w + gap_x)
    cy = top_y + row * (card_h + gap_y)
    # Soft card background
    draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=24, fill=(255, 255, 255), outline=(232, 220, 204), width=3)
    thumb = im.resize((img_w, img_h), Image.Resampling.LANCZOS)
    board.paste(thumb, (cx + 20, cy + 18))
    # Badge on top-left of image
    draw.rounded_rectangle([cx + 36, cy + 34, cx + 360, cy + 92], radius=14, fill=(42, 26, 14))
    draw.text((cx + 52, cy + 42), title, font=f_card_title, fill=(255, 243, 209))
    # Spec lines below image
    draw.text((cx + 24, cy + 934), "五官：" + muscle_spec, font=f_card_spec, fill=(65, 45, 30))
    draw.text((cx + 24, cy + 972), "调度：" + cam_spec, font=f_card_spec, fill=(135, 88, 45))

sheet_path = os.path.join(OUT_DIR, "果果3.0_八大核心情绪标准微表情总览图鉴_4K.png")
board.save(sheet_path, format="PNG")
board.save("/workspace/deliverables/果果3.0_八大核心情绪标准微表情总览图鉴_4K.png", format="PNG")
print("Saved 4K overview board:", sheet_path)

# ---------------------------------------------------------
# Build Comprehensive Director's Emotion-Action-Camera Bible (.md + .docx)
# ---------------------------------------------------------
md_content = """# 《和果果长大的日子》果果 3.0 标准微表情母图库与「情绪—动作—镜头」导演手册

## 一、3 条最新爆款样片深度拉片总结（为什么观众一秒共情？）

通过对您最新提供的 3 条同赛道爆款视频逐帧拆解，结合前期全网头部案例，提炼出引爆观众共鸣的 **四大核心长板**：

1. **`@仲颗小石榴`《半夜迷迷糊糊，也要找妈妈》（`video(13)`｜`10.9万`赞 / `6.0万`转发｜净长 `12.5s`｜`3:4` 竖版画幅）**
   - **爆火核心**：**「极致依恋感 + 奶膘肉感挤压 + 12 秒超短完播」**。
   - **表情与动作细节**：第 `0.0s` 零铺垫切入，宝宝闭着长睫毛迷迷糊糊往妈妈怀里拱，**小肉手本能地摸索贴在妈妈脸颊上**，软糯侧脸挤在妈妈脖颈旁；妈妈睁眼轻唤后，宝宝半睁水润迷糊眼往怀里钻。没有复杂剧情，仅靠“闭眼找妈贴脸”一个极致细腻的撒娇依恋动作就击穿 10.9 万人的心巴。
2. **`是抱抱乐呀`《生怕妈妈被抱走了》（`video(16)`｜`2027`赞 / `6862`转发，转发点赞比高达 `338%`！｜净长 `26.0s`）**
   - **爆火核心**：**「同一特写镜头内的情绪肌肉渐变 + 结尾双标反差」**。
   - **表情与动作细节**：第 `07s–11s` 给足 4 秒 `105mm` 正面满屏大特写——先是圆拱挑眉、100% 圆瞪葡萄眼、零笑意小O嘴的**【极致惊讶（瞳孔地震）】**，紧接着在同一镜头内眉头猛压成深V、腮帮鼓起、嘴角下撇变成**【奶凶生气】**；结尾妈妈抱住后，先冲老爸斜眼抬下巴**【傲娇“哼！”】**，再仰头对妈妈变成**【水汪汪撒娇“唔～”】**，宝妈转发给老公的欲望拉满。
3. **`@仲颗小石榴`《原来胎记，是你奔赴爱的勋章》（`video(17)`｜`1.9万`赞 / `3016`转发｜净长 `19.5s`｜`3:4` 竖版画幅）**
   - **爆火核心**：**「100% 月牙笑眼 vs 八字眉眼眶蓄泪的极致情绪反差」**。
   - **表情与动作细节**：开心时绝不是只张嘴不笑眼，而是**下眼睑卧蚕高高推起、双眼完全弯成月牙缝**；委屈时最戳人的不是满脸乱淌眼泪，而是**内眉高挑成无辜八字眉、下眼睑蓄满一汪晶莹水光欲掉未掉、下嘴唇外翻轻颤的“忍哭瞬间”**，随后扑进妈妈肩窝紧紧搂脖子。

---

## 二、果果 3.0 八大标准情绪「五官参数 × 肢体动作 × 镜头调度」工业级规范表

所有独立高清标准母图（`1080×1440` `3:4` 无字纯净版，可直接作为后续每集分镜生成的 `input_images` 参考锚点）均已归档于 `/workspace/deliverables/guoguo_expression_bible/`：

| 编号与情绪 | 标准母图文件名 | 五官微肌肉标准参数（杜绝30%半吊子表情） | 专属配套肢体动作设计 | 镜头焦段、机位与运镜调度 | 声音与配乐呼吸匹配 |
|---|---|---|---|---|---|
| **01 开心**（月牙狂喜） | `01_开心_月牙笑眼狂喜_标准参考图.png`（含 `01B` 亮眼版） | 双眉自然舒展上扬；**苹果肌与卧蚕高高推起使双眼弯成 `◠ ◠` 月牙弧**；双颊深酒窝陷落；无牙粉龈大张开怀笑 | 小脑袋向侧后方仰歪 `10°–12°`；两只小肉手在胸前欢快拍手或上下扑腾；小脚丫踢蹬 | `95mm–100mm` 竖版/近景特写（面部占画幅 `55%–60%`）；微仰拍或平视缓慢推进 `5%` | 匹配 `09_银铃咯咯笑.wav`（张口元音欢笑），轻快木吉他/尤克里里上扬 |
| **02 委屈**（蓄泪忍哭） | `02_委屈_八字眉蓄泪忍哭_标准参考图.png` | **眉心内侧高挑呈陡峭无辜八字眉**；大眼下眼睑蓄满晶莹水光泪膜（欲掉未掉最戳心）；鼻尖与双颊泛粉红；**下唇外翻盖住上唇呈颤抖鸭子扁嘴** | 小肩膀微微内缩发抖；**两只小胖手蜷缩在胸前抓紧自己的小衣服**；忍 2 秒后扑向妈妈埋肩 | `100mm–105mm` 纯正面凝视特写；镜头极慢推进 `8%` 放大眼眶水光，严禁乱切镜打断蓄泪过程 | 前 `1.5s` 配乐骤减仅留轻微吸鼻子抽气声，扁嘴颤抖配短促委屈轻哼，扑怀后再进温暖钢琴 |
| **03 撒娇**（贴妈讨抱） | `03_撒娇_黏人揉奶膘讨抱_标准参考图.png`（含 `03B` 伸手版） | 歪头 `15°–20°`；湿漉漉大眼呈半弯狗狗眼仰视；**单侧粉润奶膘挤压变形贴在妈妈毛衣/肩膀上**；小嘴微嘟呈软糯 `“唔～”` 弧度 | **两只五指小肉手死死抓紧妈妈开衫衣领**往怀里蹭；或高举双臂向上张开求抱抱 | **`90mm–95mm` 妈妈第一人称 POV 微俯拍（`15°` 俯角）**，让观众直接代入“被果果仰头讨抱”的妈妈视角 | 匹配 `10_妈妈怀里撒娇_软糯轻笑.wav` 或拉长软糯鼻音 `“唔～～”`，配八音盒/木吉他暖音 |
| **04 惊讶**（瞳孔地震） | `04_惊讶_挑眉圆眼小O嘴_标准参考图.png` | 双眉高挑成圆拱形；**上下眼睑 100% 撑圆露出完整黑葡萄虹膜与双星芒高光**；彻底去掉笑意，双腮自然下垂松弛；**小嘴微张成圆润樱桃小 `o` 型** | 原本在动的小身体瞬间像按了暂停键一样僵住；两只小肉手悬停在半空微张 | **`105mm` 正面居中满屏特写**；切入瞬间做轻微急推（Snap Zoom `4%`）强化呆滞冲击力 | **【必配 1.2s 配乐骤停留白】** + 单声清脆拨弦或 `01_呆萌吃惊_啊噢声.wav` |
| **05 害羞**（捧脸偷瞄） | `05_害羞_缩肩捧脸红晕偷瞄_标准参考图.png` | 低头收下巴侧歪 `18°`；**双颊、鼻尖与耳垂大面积浮现蜜桃粉红晕**；嘴角含蓄抿笑露深酒窝；**黑亮眼珠透过长睫毛往斜上方害羞偷瞄** | 小肩膀一高一低耸起；**两只肉乎乎的小手掌贴在自己发烫的奶膘脸颊两侧**，随后把脸埋进妈妈怀里 | `95mm–100mm` 近景特写；焦点锁死长睫毛与眼珠斜向偷瞄的灵动位移 | 轻柔害羞小奶音 `“嘿嘿～”` 轻笑 + 清脆风铃/竖琴泛音点缀 |
| **06 奶凶吃醋**（鼓腮握拳） | `06_奶凶吃醋_深V压眉鼓腮握拳_标准参考图.png` | **双眉内侧猛压呈深V字+鼻梁挤出小肉褶**；上眼睑压住虹膜上缘 `25%`；**下半张脸鼓成两团圆气包**；嘴角下拉呈紧绷倒V撇嘴 | 双手握成两只肉嘟嘟小拳头抵在胸前，或五指张开一巴掌糊在老爸嘴/脸上往外推 | `100mm–105mm` 怼脸特写或越妈妈肩反打；切镜干脆利落（单镜 `1.8s–2.2s`） | 匹配 `03_鼓腮嘟嘴_奶凶嗯声A.wav` + 沉闷可爱低音拨弦 |
| **07 迷糊困倦**（闭眼拱怀） | `07_迷糊困倦_闭眼贴妈拱怀_标准参考图.png` | 长睫毛安静垂落闭合；呼吸均匀绵长；**单侧小肉脸深陷在妈妈毛衣/枕头里挤出软糯肉团**；小嘴微张放松 | 闭着眼凭本能用小脑袋往妈妈怀里拱，一只小肉手软绵绵搭在妈妈脸侧或衣领上 | `95mm–100mm` 暖琥珀色浅景深极近特写；固定机位捕捉轻微呼吸起伏 | 极轻柔婴儿睡眠呼吸声与细碎哼唧声，极简慢速摇篮曲木吉他 |
| **08 傲娇得意**（斜眼宣示主权） | `08_傲娇得意_窝妈怀里斜眼哼_标准参考图.png` | 窝在妈妈怀里微微抬起小下巴；单侧挑眉；**眼珠大幅度横向斜睨老爸**；嘴角单侧上扬露出一颗小酒窝坏笑 | 一手稳稳抓着妈妈衣领占领阵地，冲老爸轻抬下巴“宣示主权” | `95mm` 妈妈怀抱近景特写；先拍斜眼冲右哼，0.5 秒后无缝接 `03_撒娇` 仰头看妈妈 | 匹配 `07_斜眼抓包_怀疑鼻音哼.wav`（短促傲娇 `“哼！”`） |

---

## 三、从「静态单表情」升级为「爆款连续情绪连招（Combo）」的四大实拍公式

对标 `video(13)`、`video(16)`、`video(17)`，最打动人的从来不是单一静止表情，而是**在 2～4 秒内用两张标准表情母图做 `首帧 (first_frame) → 尾帧 (last_frame)` 驱动出的微表情动态渐变**：

1. **连招 A【瞳孔地震 → 一秒奶凶】（对标 `video(16)` 338% 转发比抓包名场面）**
   - **驱动方式**：首帧传入 `04_惊讶_挑眉圆眼小O嘴` → 尾帧传入 `06_奶凶吃醋_深V压眉鼓腮握拳`（时长 `2.5s`，`105mm` 锁死同机位）。
   - **戏剧效果**：果果抓包老爸偷亲妈妈/偷抢零食时，先圆眼小O嘴呆滞 0.8 秒（配乐骤停），随即眉头肉眼可见压成深V、腮帮鼓起变身奶凶小包子！
2. **连招 B【迷糊拱怀 → 睁眼撒娇 → 斜眼傲娇哼】（对标 `video(13)` 10.9万赞 + `video(16)` 结尾反差）**
   - **驱动方式**：因为 `07_迷糊困倦`、`03_撒娇`、`08_傲娇得意` 三张母图已采用**像素级同构图（同靠妈妈奶白毛衣左肩）**，可直接做 `07 → 03`（闭眼拱怀到睁开水汪汪大眼看妈妈）或 `08 → 03`（冲老爸斜眼傲娇“哼”完，0.5 秒变脸仰头冲妈妈软糯撒娇）！
3. **连招 C【月牙狂喜 → 延迟 2 秒八字眉蓄泪委屈】（对标 `video(17)` & `video(14)` 催泪反差）**
   - **驱动方式**：首帧传入 `01_开心_月牙笑眼狂喜` → 尾帧传入 `02_委屈_八字眉蓄泪忍哭`（时长 `3.0s`）。
   - **戏剧效果**：上一秒还在没心没肺咯咯狂笑，发现被套路（如辅食碗空了/老爸假装抢走玩具）后笑容逐渐凝固，眉心挑起八字眉、眼眶瞬间蓄满泪花扁嘴忍哭，心疼感与喜剧感同时拉爆！
4. **连招 D【亮眼期待 → 被夸害羞捧脸偷瞄】（姨母笑养成必杀技）**
   - **驱动方式**：首帧传入 `01B_开心_亮眼露龈甜笑` → 尾帧传入 `05_害羞_缩肩捧脸红晕偷瞄`（时长 `2.5s`）。
   - **戏剧效果**：听到妈妈温柔夸奖“我们果果今天怎么这么帅呀？”，小家伙瞬间缩起肩膀、两只小肉手捂住泛红的奶膘脸颊，透过长睫毛害羞偷瞄镜头，评论区“云养娃姨姨”必截图收藏！

---

## 四、配套画幅与时长制片铁律（自 EP07 起全面启用）
1. **画幅升级**：主推 **`3:4` 竖版大特写画幅（`1080×1440`）**（直接对齐 `@仲颗小石榴` 10.9 万赞爆款规格，在抖音、小红书、视频号三大竖屏信息流中果果面部占比比 `16:9` 提升 **2.4 倍**，一眼看清每一丝泪光、红晕与酒窝！）。
2. **时长与开场**：锁死 **`15s–24s` 超高完播黄金时长**，**第 `0.0s` 第一帧直接上上述八大标准特写之一开场**，零废话铺垫。
"""

md_out1 = os.path.join(OUT_DIR, "果果3.0_微表情标准图鉴与情绪动作镜头设计总表.md")
md_out2 = "/workspace/deliverables/果果3.0_微表情标准图鉴与情绪动作镜头设计总表.md"
for p in [md_out1, md_out2]:
    with open(p, "w", encoding="utf-8") as f:
        f.write(md_content)

doc = Document()
style = doc.styles["Normal"]
style.font.name = "DejaVu Sans"
style.font.size = Pt(10.5)

t = doc.add_heading("《和果果长大的日子》果果 3.0 标准微表情母图库与动作镜头设计手册", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_img = doc.add_paragraph()
p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_img.add_run().add_picture(sheet_path, width=Inches(6.3))

for block in md_content.strip().split("\n\n"):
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

docx_out1 = os.path.join(OUT_DIR, "果果3.0_微表情标准图鉴与情绪动作镜头设计总表.docx")
docx_out2 = "/workspace/deliverables/果果3.0_微表情标准图鉴与情绪动作镜头设计总表.docx"
for p in [docx_out1, docx_out2]:
    doc.save(p)

# Package ZIP
zip_path = "/workspace/deliverables/和果果长大的日子_果果3.0标准表情图鉴与动作镜头手册.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for fname in sorted(os.listdir(OUT_DIR)):
        fpath = os.path.join(OUT_DIR, fname)
        if os.path.isfile(fpath):
            zf.write(fpath, arcname=f"guoguo_expression_bible/{fname}")
print(f"Created Expression Bible ZIP: {zip_path} ({os.path.getsize(zip_path)/1024/1024:.2f} MB)")
