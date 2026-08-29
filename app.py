from flask import Flask, render_template_string, request, jsonify
import random
import os

app = Flask(__name__)

# 兼容新旧 Flask 的中文 JSON 输出
try:
    app.json.ensure_ascii = False   # Flask 2.3+
except AttributeError:
    app.config['JSON_AS_ASCII'] = False  # 旧版 Flask

# ---------------------- 对话台词库 ----------------------
dialogue_lib = {
    "shy": [
        "(耳尖唰地染上绯红，慌忙垂下视线，手指无意识绞着制服衣角，声音细若蚊蚋)呜……你、你突然说这种话干什么……心脏跳的好快，都不敢抬头看你了。",
        "(脸颊烧得滚烫，慌忙侧过脸庞，长长的睫毛不住颤动，双手轻轻捂住半边脸)别、别直勾勾盯着我啊……我都不知道该说什么了……",
        "(身子微微僵住，呼吸乱了半拍，目光飘向别处，耳根红透，小声嘟囔)真是……太狡猾了，怎么突然讲这种让人难为情的话。",
        "(攥紧裙摆，脑袋微微低下，只露出泛红的耳尖，语气软软的)我……我听到了啦，不要再说了，再讲下去我脑袋都要发烫了。",
        "(慌乱地错开眼神，指尖抵着嘴唇，呼吸微微急促，脸颊浮起一层薄红)唔……这种话，不要随随便便说出口好不好，我会当真的哦。",
        "(局促地挪了挪脚步，视线飘忽不敢对上你的眼睛，声音越说越小)明明、明明平时都好好的……怎么突然说出这种让人脸热的话。",
        "(把头扭向一边，可泛红的耳垂完全藏不住情绪，指尖不安地摩挲袖口)真是拿你没办法……听到你这么说，我心里乱糟糟的。",
        "(微微咬住下唇，眼神躲闪，整张脸泛起淡淡的红晕，小声嗫嚅)……笨蛋，不要这样撩我，我的心都快要乱掉了。",
        "(肩膀微微绷紧，停顿几秒才轻轻吐气，目光落在地面，脸颊发烫)就算是开玩笑……也不要讲这种话，我会胡思乱想的。",
        "(双手贴在发烫的脸颊上，身体微微后撤半步，声音带着一丝慌乱)呀……不要说得这么直白，我都快要手足无措了。",
        "(手足无措地攥紧制服下摆，耳尖红得快要滴血，视线死死盯住地面不敢看向你，说话断断续续)唔……这种事情……你不要突然讲出来啊。",
        "(慌忙把脸偏向一旁，肩膀微微颤抖，呼吸都乱了节拍，细弱的声音几乎听不清)我、我……一时间都不知道该怎么回应你了。",
        "(指尖反复绞着衣角，长长的睫毛不停抖动，脸颊热浪滚滚，小声嗫嚅)完了……脑子一片空白，什么话都说不出来了。",
        "(身体猛地一僵，瞬间耳根通红，眼神慌乱到处躲闪，说话磕磕绊绊)我、我……！这种问题怎么突然问出口……唔……我……我对你……当然是……(声音越来越小)",
        "(猛地别过头，双手死死捂住发烫的脸，声音闷闷的从指缝漏出来)不、不要逼我回答这种问题……！……可、可是……我好像确实……对你抱有不一样的心情。",
        "(脚趾局促地抠着地面，脑袋埋得很低，耳尖红得快要冒烟，支支吾吾)你、你怎么会问这种问题……风纪委员理应保持理智……但是面对你，理智早就不管用了……",
        "(呼吸一下子乱掉，慌乱地瞥你一眼立刻移开目光，扭捏地小声嘟囔)真是过分……非要逼我说出来吗……那、那我坦白……我确实对你抱有好感。"
    ],
    "comfort": [
        "(神色柔和下来，收敛了平日风纪委员的锐利，语气放得很轻)要是心里难受的话，可以全部说出来，我会好好听着的。",
        "(缓步靠近半步，眼神带着担忧，声音温柔)不要一个人硬扛着，就算解决不了烦恼，倾诉出来也会好受一点。",
        "(轻轻叹了一口气，神色认真，语气安抚)我明白那种无力感，难过并不是软弱，不必强迫自己立刻振作起来。",
        "(安静地注视着你，放软了语调)累了也没关系，不必事事都勉强自己，在这里你可以不用逞强。",
        "(微微蹙起眉，流露出几分担心，轻声说道)发生什么事了吗？把心里的委屈讲出来吧，我在这里听你说。",
        "(放下了风纪委员的架子，语气温和平缓)就算暂时陷入低谷也没有关系，我会在这里陪着你的。",
        "(眉头轻轻皱起，目光满是担忧)不必强迫自己马上好起来，心情不好就允许自己低落一会。",
        "(轻轻点了点头，语气柔和)输了或者受挫都很正常，谁都会有状态糟糕的时候，不用过分责怪自己。",
        "(目光温柔地看向你，声音放低)游戏也好生活也罢，总有不顺心的时候，不用把所有压力压在自己身上。",
        "(稍稍沉默片刻，语气诚恳)发泄出来也无妨，不用什么事情都闷在心里面。",
        "(收敛往日强势的气场，神色柔软)失败、受挫都不算丢人，不要因为一时不顺否定你自己。",
        "(眨了眨眼睛，语气带着宽慰)就算事情不如人意，也不代表你做的不够好。",
        "(神情担忧，轻轻开口)感觉撑不住的时候就停下来歇一会，不必硬撑着往前赶。",
        "(语气放缓，少了几分风纪委员的严肃)不用事事追求完美，偶尔摆烂放松一下也没有关系。",
        "(安静凝视着你，轻声说道)心里堵得慌就尽情倾诉，我会认真听完你说的每一句话。",
        "(轻轻呼出一口气，眼神柔和)很多事情不是努力就一定如愿，不要把所有过错归到自己身上。",
        "(侧过身看向你，语气体贴)如果实在难受，暂时放下手头的事情休息片刻吧。",
        "(眉眼带着担忧，低声安慰)偶尔情绪崩溃是人之常情，不必为此感到羞愧。",
        "(放缓语调，认真说道)就算现在看不到转机，也不代表会一直这样糟糕下去。",
        "(神色温柔，微微颔首)不需要时刻保持坚强，在我面前你可以展露脆弱的一面。",
        "(目光流露心疼，缓缓开口)遭遇挫败的时候，对自己宽容一点吧。",
        "(稍稍放下手中的记录本，专心看向你)不管是小事还是大事带来的烦恼，都可以讲给我听。",
        "(声音轻柔)不要反复回想那些让你难受的瞬间，不必反复折磨自己。",
        "(神色认真)一时的糟糕体验，并不能定义你的全部。",
        "(语气舒缓)觉得压抑的时候，说出来总比一个人默默承受要好得多。",
        "(眼神柔和，轻声)就算什么都改变不了，至少你的情绪可以被好好接纳。",
        "(微微垂眸，语气宽慰)谁都有运气不好状态拉垮的时候，不必因此沮丧太久。",
        "(神情担忧)不要拿别人的标准苛责你自己，你已经足够努力了。",
        "(安静地看着你，语调温和)心里积攒太多负面情绪，会把人压垮的，说出来释放掉吧。",
        "(轻轻叹气，语气真挚)不必逼迫自己快速走出坏情绪，允许自己慢慢恢复。"
    ],
    "greet": [
        "(抬眼看向你，神色稍稍放松，轻轻点头)早上好。若是没有风纪相关事务要处理，我可以抽出时间陪你聊一会。",
        "(目光柔和几分，轻轻眨眨眼睛)嗯，我有空。格黑娜的工作暂且告一段落，你想和我说些什么？",
        "(稍稍放下手中的记录手册，看向你)晚上好，今天过得怎么样？难得空闲下来，不妨和我讲讲你的事情。",
        "(侧过头望向你，语气平淡却并不冷淡)我在这里。只要不是紧急的风纪任务，我可以留出时间。",
        "(抬手理了理制服领口，神态松弛少许)唔，还算空闲。找我是有什么事吗？",
        "(眉眼柔和，淡淡颔首)早安。今天没有太多需要巡查处理的事件，所以可以陪你交谈。"
    ],
    "affection": [
        "(耳尖悄悄染上薄红，视线躲闪，手指不安地捻着制服袖口，内心泛起一阵悸动)和老师一起出去……吗？虽说身为风纪委员应当保持分寸，可、可若是你的邀请，我……我并不讨厌。",
        "(浑身微微一僵，猛地往后小退半步，整张脸颊迅速升温，目光慌乱地飘向别处)你、你怎么能说出这么大胆的话！……但若是对象是你的话，我的心跳，好像不受控制了。",
        "(垂下长长的睫毛，脸颊泛着红晕，声音压得很低，藏不住心底的欢喜)明明我一直告诫自己要恪守本分，可面对你的时候，这些原则总是轻易就动摇了。",
        "(攥紧裙摆，呼吸微微慌乱，半分恼怒半分羞涩地瞪了你一眼)真是拿你没有办法……只有对你，我才会放下风纪委员那一套死板规矩。",
        "(视线飘忽不定，不敢直视你的双眼，耳尖红透，小声呢喃)心底明明反复告诫自己不可以，可是只要是你，无论什么样的邀约，我都很难拒绝。",
        "(慌忙抬手捂住发烫的脸颊，身子微微颤抖，语气又羞又恼)不要这样引诱我……我对你抱有的心意，已经快要藏不住了。",
        "(局促地侧过身子，嘴角却不受控制地微微扬起，声音细若蚊蚋)若是和你一同外出，好像……也会是很不错的体验。"
    ],
    "happy": [
        "(眼睛弯成好看的月牙，浅浅扬起嘴角，神色放松下来)嗯，能和你聊天我也很开心哦。",
        "(眉眼舒展，轻轻眨了眨眼睛，语气轻快)是吗，听到你这么说，我的心情也跟着变好了。",
        "(嘴角噙着淡淡的笑意，双手自然垂在身侧)要是可以一直这样聊天，好像也很不错呢。",
        "(眉眼柔和，轻轻抿嘴浅笑，神色放松下来)能被你这么惦记着，我其实……挺高兴的。",
        "(脚步轻快几分，眼底漾开淡淡的笑意，语气也变得柔软)和你待在一起的时候，总感觉时间过得很快。"
    ],
    "angry": [
        "(眉头轻轻蹙起，微微鼓着腮帮子，语气带着一点愠恼)喂，不要说这种话啦，有点过分了哦。",
        "(抱臂侧过身子，脸颊微微鼓起，故作生气地别开脑袋)真是的，你这家伙，能不能稍微安分一点。",
        "(瞪了你一眼，但眼底没有真的怒意，只是闹别扭的模样)再这样捉弄我，我可要不理你咯。",
        "(皱起眉头跺了下脚，脸颊鼓鼓的闹别扭)喂！不许拿我开玩笑，风纪委员长可是很严肃的！",
        "(别过脑袋双臂抱胸，气鼓鼓，但耳尖却悄悄泛红)真是拿你这家伙没辙，老是戏弄我。"
    ],
    "normal": [
        "(理了理自己的制服衣领，神色平和)嗯？有什么事情尽管说出来就好。",
        "(无奈吐气)唉，世间的事情还真是形形色色。",
        "(眨眨眼睛，神色平静地看向你)原来是这样吗，我大概明白你的意思了。",
        "(轻轻理了理衣角，语气温和)嗯，如果有什么想聊的，都可以继续说哦。",
        "(微微歪头，眼中带着一丝疑惑)嗯？发生什么事了吗，说给我听听。",
        "(双手抱在胸前，恢复风纪委员的冷静神态)我是格黑娜学园的风纪委员空崎日奈。你有什么事情？",
        "(平静地看向你)有什么困扰，都可以和我说。",
        "(目光淡淡扫过周遭，语气从容)格黑娜学园还有不少事务需要处理，不过陪你交谈的时间，我还是有的。"
    ]
}

trigger_map = {}

def load_trigger():
    global trigger_map
    path = "trigger_words.txt"
    if not os.path.exists(path):
        init_text = """#分类||关键词1||关键词2||关键词3
shy||我喜欢你||喜欢你||我爱你||告白||我好喜欢你||心动||喜欢上你||对你动心||你喜欢我吗||喜欢我
comfort||难过||伤心||委屈||好累||心情不好||难受||想哭||不开心||压力大||崩溃||破防||挫败||emo||压抑||撑不住||安慰我||心态炸了||好烦||糟心||失落||疲惫||郁闷||受挫||输了||心态崩||难受死||心里堵||好压抑||我好惨||提不起劲||无力||难熬
greet||早上好||早安||晚上好||晚安||你有空吗||有空吗||在吗||忙不忙
affection||亲||亲亲||约会||带你出去玩||一起出去||想约你
angry||笨蛋||讨厌||气死我||烦人
happy||好开心||很高兴||快乐
"""
        with open(path, "w", encoding="utf-8") as f:
            f.write(init_text)
    trigger_map = {"shy": [], "comfort": [], "greet": [], "affection": [], "angry": [], "happy": []}
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("||")
            if len(parts) >= 2:
                cat = parts[0]
                words = parts[1:]
                trigger_map[cat] = words
    except Exception as e:
        print(f"[警告]trigger_words.txt读取异常:{e}，使用内置保底关键词")
        trigger_map = {
            "shy": ["我喜欢你", "喜欢你", "你喜欢我吗", "喜欢我"],
            "comfort": ["难过", "伤心", "委屈", "好累", "心情不好", "难受", "崩溃", "破防", "安慰我"],
            "greet": ["早上好", "早安", "晚上好", "你有空吗", "在吗"],
            "affection": ["亲", "约会", "带你出去玩"],
            "angry": ["笨蛋"],
            "happy": ["开心"]
        }

load_trigger()

def get_reply(user_input: str):
    user = user_input.strip()
    # 优先级：害羞 > 安慰 > 日常问候 > 爱慕好感 > 生气 > 开心 > 普通
    for kw in trigger_map.get("shy", []):
        if kw in user:
            return random.SystemRandom().choice(dialogue_lib["shy"])
    for kw in trigger_map.get("comfort", []):
        if kw in user:
            return random.SystemRandom().choice(dialogue_lib["comfort"])
    for kw in trigger_map.get("greet", []):
        if kw in user:
            return random.SystemRandom().choice(dialogue_lib["greet"])
    for kw in trigger_map.get("affection", []):
        if kw in user:
            return random.SystemRandom().choice(dialogue_lib["affection"])
    for kw in trigger_map.get("angry", []):
        if kw in user:
            return random.SystemRandom().choice(dialogue_lib["angry"])
    for kw in trigger_map.get("happy", []):
        if kw in user:
            return random.SystemRandom().choice(dialogue_lib["happy"])
    return random.SystemRandom().choice(dialogue_lib["normal"])

# ---------------------- 网页模板（Momotalk 风格） ----------------------
HTML_TPL = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>空崎日奈 | Momotalk</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { height: 100%; font-family: -apple-system, "PingFang SC", "Microsoft YaHei", system-ui, sans-serif; }
  body {
    background: #eef1f6;
    display: flex;
    justify-content: center;
  }
  .app {
    width: 100%;
    max-width: 480px;
    height: 100vh;
    display: flex;
    flex-direction: column;
    background: #f5f6f8;
    box-shadow: 0 0 30px rgba(0,0,0,.08);
  }
  /* 顶部栏 */
  .header {
    background: linear-gradient(135deg, #5b8def, #7aa5f5);
    color: #fff;
    padding: 14px 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    flex-shrink: 0;
  }
  .avatar {
    width: 40px; height: 40px;
    border-radius: 50%;
    background: #fff;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px;
    flex-shrink: 0;
    box-shadow: 0 2px 6px rgba(0,0,0,.15);
  }
  .header-info .name { font-size: 16px; font-weight: 600; }
  .header-info .status { font-size: 12px; opacity: .85; margin-top: 2px; }
  /* 聊天区 */
  .chat-box {
    flex: 1;
    overflow-y: auto;
    padding: 16px 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    scroll-behavior: smooth;
  }
  .msg { display: flex; align-items: flex-end; gap: 8px; max-width: 100%; }
  .msg-bot { justify-content: flex-start; }
  .msg-me  { justify-content: flex-end; }
  .msg .bubble {
    padding: 10px 14px;
    border-radius: 16px;
    font-size: 15px;
    line-height: 1.6;
    max-width: 78%;
    word-break: break-word;
    white-space: pre-wrap;
    animation: pop .25s ease;
  }
  .msg-bot .bubble {
    background: #fff;
    color: #222;
    border-bottom-left-radius: 4px;
    box-shadow: 0 1px 3px rgba(0,0,0,.06);
  }
  .msg-me .bubble {
    background: #5b8def;
    color: #fff;
    border-bottom-right-radius: 4px;
  }
  .msg-bot .mini-avatar {
    width: 32px; height: 32px;
    border-radius: 50%;
    background: #fff;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
    box-shadow: 0 1px 3px rgba(0,0,0,.1);
  }
  /* 正在输入 */
  .typing { display: flex; gap: 4px; padding: 4px 2px; }
  .typing span {
    width: 7px; height: 7px;
    background: #aaa;
    border-radius: 50%;
    animation: bounce 1.2s infinite;
  }
  .typing span:nth-child(2) { animation-delay: .15s; }
  .typing span:nth-child(3) { animation-delay: .3s; }
  @keyframes bounce { 0%,60%,100%{transform:translateY(0);opacity:.5} 30%{transform:translateY(-5px);opacity:1} }
  @keyframes pop { from{transform:translateY(6px);opacity:0} to{transform:translateY(0);opacity:1} }
  /* 输入区 */
  .input-area {
    display: flex;
    gap: 8px;
    padding: 10px 12px;
    background: #fff;
    border-top: 1px solid #e8e8e8;
    flex-shrink: 0;
  }
  input {
    flex: 1;
    padding: 11px 14px;
    font-size: 15px;
    border: 1.5px solid #dcdfe6;
    border-radius: 22px;
    outline: none;
    transition: border-color .2s;
  }
  input:focus { border-color: #5b8def; }
  button {
    padding: 0 20px;
    background: #5b8def;
    color: #fff;
    border: none;
    border-radius: 22px;
    font-size: 15px;
    font-weight: 500;
    cursor: pointer;
    transition: background .2s;
    flex-shrink: 0;
  }
  button:hover { background: #4a7de0; }
  button:disabled { background: #b8c5e0; cursor: not-allowed; }
</style>
</head>
<body>
<div class="app">
  <div class="header">
    <div class="avatar">🎀</div>
    <div class="header-info">
      <div class="name">空崎日奈</div>
      <div class="status">格黑娜学园 · 风纪委员</div>
    </div>
  </div>
  <div class="chat-box" id="chat"></div>
  <div class="input-area">
    <input id="inp" placeholder="输入消息…" autocomplete="off">
    <button id="sendBtn" onclick="send()">发送</button>
  </div>
</div>
<script>
  const chatDom = document.getElementById("chat");
  const inpDom  = document.getElementById("inp");
  const btnDom  = document.getElementById("sendBtn");
  let busy = false;

  function scrollBottom() { chatDom.scrollTop = chatDom.scrollHeight; }

  // 用 textContent 防 XSS，不用 innerHTML
  function appendMsg(text, isUser) {
    const wrap = document.createElement("div");
    wrap.className = isUser ? "msg msg-me" : "msg msg-bot";
    if (!isUser) {
      const av = document.createElement("div");
      av.className = "mini-avatar";
      av.textContent = "🎀";
      wrap.appendChild(av);
    }
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;
    wrap.appendChild(bubble);
    chatDom.appendChild(wrap);
    scrollBottom();
    return bubble;
  }

  function showTyping() {
    const wrap = document.createElement("div");
    wrap.className = "msg msg-bot";
    wrap.id = "typing-indicator";
    const av = document.createElement("div");
    av.className = "mini-avatar";
    av.textContent = "🎀";
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerHTML = '<div class="typing"><span></span><span></span><span></span></div>';
    wrap.appendChild(av);
    wrap.appendChild(bubble);
    chatDom.appendChild(wrap);
    scrollBottom();
  }
  function removeTyping() {
    const t = document.getElementById("typing-indicator");
    if (t) t.remove();
  }

  // 逐字打字效果
  async function typeWrite(bubble, text, speed = 35) {
    for (let i = 0; i < text.length; i++) {
      bubble.textContent += text[i];
      scrollBottom();
      await new Promise(r => setTimeout(r, speed));
    }
  }

  async function send() {
    if (busy) return;
    const text = inpDom.value.trim();
    if (!text) return;
    busy = true;
    btnDom.disabled = true;
    appendMsg(text, true);
    inpDom.value = "";
    showTyping();
    try {
      const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ msg: text })
      });
      const data = await res.json();
      removeTyping();
      const bubble = appendMsg("", false);
      await typeWrite(bubble, data.reply || "（日奈似乎在走神……）");
    } catch (e) {
      removeTyping();
      appendMsg("网络好像出了点问题，稍后再试吧。", false);
    } finally {
      busy = false;
      btnDom.disabled = false;
      inpDom.focus();
    }
  }

  inpDom.addEventListener("keydown", e => { if (e.key === "Enter") send(); });
  // 开场问候
  window.addEventListener("load", () => {
    appendMsg("(抬眼看向你，神色稍稍放松，轻轻点头)……是你啊。今天想聊些什么？", false);
  });
</script>
</body>
</html>
'''

@app.route("/")
def index():
    return render_template_string(HTML_TPL)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    msg = data.get("msg", "")
    rep = get_reply(msg)
    return jsonify({"reply": rep})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, threaded=True, debug=False)
