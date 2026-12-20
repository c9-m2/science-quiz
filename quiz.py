import os
import random
import time
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Science Quiz", layout="centered")

# ---------- Theme: dark gray on indigo ----------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(160deg, #1b1f3b 0%, #26295c 45%, #171a33 100%);
        color: #e6e8f2;
    }
    h1, h2, h3, h4, p, label, span, div { color: #e6e8f2; }
    h1 { text-align: center; letter-spacing: 1px; }

    .stButton > button {
        background: #2f3349;
        color: #e6e8f2;
        border: 1px solid #4a4f7a;
        border-radius: 12px;
        padding: 14px 18px;
        font-size: 18px;
        text-align: left;
        transition: all 0.15s ease;
    }
    .stButton > button:hover {
        background: #3d4270;
        border-color: #8a90d6;
        transform: translateY(-1px);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #4b57c9, #6a5acd);
        border: none;
        color: white;
        text-align: center;
        font-weight: 700;
    }

    [data-testid="stMetric"] {
        background: rgba(47, 51, 73, 0.85);
        border: 1px solid #4a4f7a;
        border-radius: 14px;
        padding: 12px 18px;
    }
    [data-testid="stMetricValue"] { color: #b8bdff; }

    .qcard {
        background: rgba(47, 51, 73, 0.9);
        border: 1px solid #4a4f7a;
        border-radius: 16px;
        padding: 22px 24px;
        margin: 14px 0 18px;
        font-size: 24px;
        font-weight: 600;
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Sounds: generated in the browser, no audio files ----------
def play_sound(kind):
    """kind is 'correct' or 'wrong'. A fresh id makes the sound play once per answer."""
    if kind == "correct":
        # two bright rising notes
        notes = "[[660, 0, 0.15, 'sine'], [880, 0.12, 0.30, 'sine'], [1320, 0.26, 0.40, 'sine']]"
    else:
        # two low, harsh notes
        notes = "[[200, 0, 0.25, 'sawtooth'], [140, 0.2, 0.45, 'sawtooth']]"
    components.html(
        f"""
        <script>
        // run-id: {time.time()}
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const notes = {notes};
        notes.forEach(([freq, start, end, type]) => {{
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = type;
            osc.frequency.value = freq;
            gain.gain.setValueAtTime(0.0001, ctx.currentTime + start);
            gain.gain.exponentialRampToValueAtTime(0.25, ctx.currentTime + start + 0.02);
            gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + end);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(ctx.currentTime + start);
            osc.stop(ctx.currentTime + end + 0.05);
        }});
        </script>
        """,
        height=0,
    )


# ---------- Question bank ----------
# Each question: (question, [4 options], index of the correct option)
BANK = {
    "Math": [
        ("What is 12 x 12?", ["124", "144", "154", "134"], 1),
        ("What is the square root of 81?", ["7", "8", "9", "10"], 2),
        ("What is 15% of 200?", ["20", "25", "30", "35"], 2),
        ("How many degrees are in a triangle?", ["90", "180", "270", "360"], 1),
        ("What is 2 to the power of 5?", ["16", "25", "32", "64"], 2),
        ("What is the derivative of x squared?", ["x", "2x", "x squared", "2"], 1),
        ("Which number is prime?", ["21", "27", "29", "33"], 2),
        ("What is 7 x 8?", ["54", "56", "58", "64"], 1),
        ("What is the value of pi, roughly?", ["2.14", "3.14", "4.14", "3.41"], 1),
        ("What is 100 divided by 4?", ["20", "25", "40", "30"], 1),
    ],
    "Animals": [
        ("Which is the largest animal on Earth?", ["Elephant", "Blue whale", "Giraffe", "Shark"], 1),
        ("Which animal is the fastest on land?", ["Lion", "Horse", "Cheetah", "Leopard"], 2),
        ("How many legs does a spider have?", ["6", "8", "10", "12"], 1),
        ("Which bird cannot fly?", ["Eagle", "Penguin", "Parrot", "Owl"], 1),
        ("What do pandas mainly eat?", ["Fish", "Meat", "Bamboo", "Fruit"], 2),
        ("Which animal is the ship of the desert?", ["Horse", "Camel", "Donkey", "Goat"], 1),
        ("Which mammal can truly fly?", ["Bat", "Flying squirrel", "Ostrich", "Kangaroo"], 0),
        ("A baby kangaroo is called a?", ["Cub", "Joey", "Calf", "Pup"], 1),
        ("Which animal has the longest neck?", ["Camel", "Giraffe", "Ostrich", "Horse"], 1),
        ("How many hearts does an octopus have?", ["1", "2", "3", "4"], 2),
    ],
    "Chemistry": [
        ("What is the chemical symbol for water?", ["H2O", "CO2", "O2", "NaCl"], 0),
        ("What is the chemical symbol for gold?", ["Ag", "Au", "Gd", "Go"], 1),
        ("Which gas do plants absorb?", ["Oxygen", "Nitrogen", "Carbon dioxide", "Hydrogen"], 2),
        ("What is the pH of pure water?", ["1", "5", "7", "10"], 2),
        ("What is table salt made of?", ["NaCl", "KCl", "CaCO3", "NaOH"], 0),
        ("Which element has atomic number 1?", ["Helium", "Hydrogen", "Lithium", "Carbon"], 1),
        ("Which gas is most abundant in the air?", ["Oxygen", "Nitrogen", "Argon", "Carbon dioxide"], 1),
        ("What is the symbol for sodium?", ["S", "So", "Na", "N"], 2),
        ("What is the symbol for iron?", ["Ir", "Fe", "In", "I"], 1),
        ("Which acid is found in the stomach?", ["Sulfuric", "Hydrochloric", "Nitric", "Acetic"], 1),
    ],
    "General Science": [
        ("Which planet is closest to the Sun?", ["Venus", "Earth", "Mercury", "Mars"], 2),
        ("What is the unit of electric current?", ["Volt", "Ampere", "Ohm", "Watt"], 1),
        ("How many bones are in an adult human body?", ["156", "206", "256", "306"], 1),
        ("What force keeps us on the ground?", ["Magnetism", "Friction", "Gravity", "Inertia"], 2),
        ("Which organ pumps blood in the body?", ["Liver", "Lungs", "Heart", "Kidney"], 2),
        ("What is the speed of light, about?", ["300,000 km/s", "30,000 km/s", "3,000 km/s", "3 million km/s"], 0),
        ("Which is the hardest natural material?", ["Iron", "Diamond", "Quartz", "Steel"], 1),
        ("A scientist who studies rocks is a?", ["Biologist", "Geologist", "Chemist", "Botanist"], 1),
        ("Which planet is known as the Red Planet?", ["Jupiter", "Mars", "Saturn", "Venus"], 1),
        ("What is the unit of force?", ["Joule", "Pascal", "Newton", "Watt"], 2),
    ],
}

OPTION_LABELS = ["A", "B", "C", "D"]


# ---------- Shared leaderboard ----------
# cache_resource keeps ONE list in the server's memory, shared by everyone
# who opens the link. It resets if the app restarts or goes to sleep.
@st.cache_resource
def get_leaderboard():
    return []


def save_score(name, score, total, categories):
    board = get_leaderboard()
    board.append(
        {
            "name": name,
            "score": score,
            "total": total,
            "cats": ", ".join(categories),
            "time": time.strftime("%Y-%m-%d %H:%M"),
        }
    )


def show_leaderboard():
    board = sorted(get_leaderboard(), key=lambda r: (-r["score"], r["total"]))
    st.subheader("Leaderboard | قائمة التصنيف")
    if not board:
        st.info("No scores yet. Be the first! | لا توجد نتائج بعد")
        return
    medals = ["🥇", "🥈", "🥉"]
    rows = []
    for pos, row in enumerate(board, start=1):
        rows.append(
            {
                "Rank": medals[pos - 1] if pos <= 3 else pos,
                "Name": row["name"],
                "Score": f"{row['score']} / {row['total']}",
                "Categories": row["cats"],
                "Date": row["time"],
            }
        )
    st.dataframe(rows, use_container_width=True, hide_index=True)


# ---------- State ----------
def start_quiz(categories, minutes):
    pool = []
    for cat in categories:
        pool.extend(BANK[cat])
    random.shuffle(pool)
    st.session_state.questions = pool
    st.session_state.q_index = 0
    st.session_state.score = 0
    st.session_state.answered = False
    st.session_state.chosen = None
    st.session_state.end_time = time.time() + minutes * 60
    st.session_state.categories = list(categories)
    st.session_state.saved = False
    st.session_state.stage = "play"


if "stage" not in st.session_state:
    st.session_state.stage = "welcome"

# ---------- Welcome screen: logo + project credits ----------
if st.session_state.stage == "welcome":
    logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
    if os.path.exists(logo_path):
        left, middle, right = st.columns([1, 1.2, 1])
        with middle:
            st.image(logo_path, use_container_width=True)

    st.markdown(
        """
        <div style="text-align:center; margin-top:10px;">
            <div style="font-size:20px; color:#b8bdff;">University of Basrah | جامعة البصرة</div>
            <div style="font-size:18px; color:#9aa0d6; margin-bottom:26px;">
                Mechatronics Engineering | هندسة الميكاترونكس
            </div>
            <div style="font-size:42px; font-weight:800; margin-bottom:6px;">Science Quiz</div>
            <div style="font-size:30px; margin-bottom:28px;">مسابقة العلوم</div>
            <div style="font-size:16px; color:#9aa0d6;">Prepared by | إعداد</div>
            <div style="font-size:24px; font-weight:700; margin-top:6px;">Muntadhar Al-Asadi | منتظر الأسدي</div>
            <div style="font-size:24px; font-weight:700; margin-bottom:30px;">Hussein Al-Maliki | حسين المالكي</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    player = st.text_input("Your name | اسمك", max_chars=30)
    if st.button(
        "Continue | متابعة",
        type="primary",
        use_container_width=True,
        disabled=not player.strip(),
    ):
        st.session_state.player = player.strip()
        st.session_state.stage = "menu"
        st.rerun()

    with st.expander("Leaderboard | قائمة التصنيف"):
        show_leaderboard()

# ---------- Menu ----------
if st.session_state.stage == "menu":
    st.title("Science Quiz | مسابقة العلوم")
    st.write("Choose your categories and how much time you want.")

    cats = st.multiselect(
        "Categories | الأقسام", list(BANK.keys()), default=list(BANK.keys())
    )
    minutes = 1.0  # fixed: one minute, +2 seconds for every correct answer
    st.info("Time: 1 minute. Every correct answer adds 2 seconds. | الوقت دقيقة، وكل جواب صحيح يزيد ثانيتين")

    if st.button("Start | ابدأ", type="primary", disabled=not cats, use_container_width=True):
        start_quiz(cats, minutes)
        st.rerun()

# ---------- Play ----------
elif st.session_state.stage == "play":
    remaining = int(st.session_state.end_time - time.time())
    questions = st.session_state.questions
    i = st.session_state.q_index

    if remaining <= 0 or i >= len(questions):
        st.session_state.stage = "result"
        st.rerun()

    q, options, correct = questions[i]

    top1, top2 = st.columns(2)
    bonus_active = time.time() < st.session_state.get("bonus_until", 0)
    top1.metric(
        "Time left",
        f"{remaining // 60}:{remaining % 60:02d}",
        delta="+2 sec" if bonus_active else None,
    )
    top2.metric("Score", st.session_state.score)
    st.progress(min(1.0, i / len(questions)))

    st.caption(f"Question {i + 1} of {len(questions)}")
    st.markdown(f'<div class="qcard">{q}</div>', unsafe_allow_html=True)

    if not st.session_state.answered:
        for idx, option in enumerate(options):
            if st.button(f"{OPTION_LABELS[idx]}.  {option}", key=f"opt_{i}_{idx}", use_container_width=True):
                st.session_state.answered = True
                st.session_state.chosen = idx
                st.session_state.play_sound = "correct" if idx == correct else "wrong"
                if idx == correct:
                    st.session_state.score += 1
                    st.session_state.end_time += 2   # +2 seconds for a correct answer
                    st.session_state.bonus_until = time.time() + 3   # show +5 for 3 seconds
                st.rerun()
        # refresh every second so the timer keeps moving
        time.sleep(1)
        st.rerun()
    else:
        # play the sound once, right after the answer
        if st.session_state.get("play_sound"):
            play_sound(st.session_state.play_sound)
            st.session_state.play_sound = None

        chosen = st.session_state.chosen
        for idx, option in enumerate(options):
            text = f"{OPTION_LABELS[idx]}.  {option}"
            if idx == correct:
                st.success(text)
            elif idx == chosen:
                st.error(text)
            else:
                st.write(text)
        if st.button("Next | التالي", type="primary", use_container_width=True):
            st.session_state.q_index += 1
            st.session_state.answered = False
            st.session_state.chosen = None
            st.rerun()

# ---------- Result ----------
elif st.session_state.stage == "result":
    total = st.session_state.q_index
    score = st.session_state.score
    st.title("Result | النتيجة")
    st.write(f"Player: **{st.session_state.get('player', 'Guest')}**")

    # save the score once, not on every refresh
    if not st.session_state.get("saved", False):
        save_score(
            st.session_state.get("player", "Guest"),
            score,
            total,
            st.session_state.get("categories", []),
        )
        st.session_state.saved = True
    st.metric("Correct answers", f"{score} / {total}")
    if total:
        pct = score / total
        st.progress(pct)
        if pct >= 0.8:
            st.success("Excellent! ممتاز")
        elif pct >= 0.5:
            st.info("Good job! جيد")
        else:
            st.warning("Keep practicing! استمر بالتدريب")
    show_leaderboard()
    if st.button("Play again | العب مرة ثانية", type="primary", use_container_width=True):
        st.session_state.stage = "menu"
        st.rerun()
