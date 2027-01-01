
import streamlit as st
import requests
import cv2
import random
import time
import math
import threading
import pandas as pd
import uuid
import base64

from cvzone.HandTrackingModule import HandDetector
from streamlit_webrtc import webrtc_streamer
from streamlit_autorefresh import st_autorefresh


# ---------------- PAGE SETTINGS ----------------

@st.cache_data(ttl=3600)
def get_ice_servers():

    key_id = st.secrets["TURN_KEY_ID"]
    secret = st.secrets["TURN_KEY_API_TOKEN"]

    response = requests.post(
        f"https://rtc.live.cloudflare.com/v1/turn/keys/{key_id}/credentials/generate-ice-servers",

        headers={
            "Authorization": f"Bearer {secret}"
        },

        json={
            "ttl": 7200
        },

        timeout=15
    )

    response.raise_for_status()

    return response.json()["iceServers"]

st.set_page_config(
    page_title="STEM Balloon Challenge",
    page_icon="➤",
    layout="wide"
)

import streamlit as st
import base64

import os

# Get the folder where balloon.py is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Video file path
video_path = os.path.join(
    BASE_DIR,
    "balloongame.mp4"
)
video_path = os.path.join(
    BASE_DIR,
    "balloongame.mp4"
)

# Check whether video exists
if not os.path.exists(video_path):

    st.error(
        f"Video file not found: {video_path}"
    )

    st.stop()

# Read video only once
with open(video_path, "rb") as video_file:

    video_bytes = video_file.read()

# Convert video into Base64
video_base64 = base64.b64encode(
    video_bytes
).decode("utf-8")


# Background video
st.markdown(
    f"""
    <style>
    .stApp {{
        background: transparent !important;
    }}

    video {{
        position: fixed;
        right: 0;
        bottom: 0;
        min-width: 100%;
        min-height: 100%;
        width: 100%;
        height: 100%;
        object-fit: cover;
        z-index: -1;
    }}

    h1, h2, h3 {{
        text-align: center !important;
        color: #F3EEE5 !important;
    }}

    p, label {{
        color: #F3EEE5 !important;
    }}

    </style>

    <video autoplay muted loop playsinline>
        <source src="data:video/mp4;base64,{video_base64}" type="video/mp4">
    </video>
    """,
    unsafe_allow_html=True
)
# st.markdown("""
# # <style>
# # .stApp {
# #     background: #FF6800 !important;
# # }
# # .stApp {
# #     background-image: url("https://your-image-url.jpg");
# #     background-size: cover;
# #     background-position: center;
# #     background-repeat: no-repeat;
# #     background-attachment: fixed;
# # }
# # h1,h2,h3 {
# #     text-align: center !important;
# # }
# #  p, label {
# #     color:#F3EEE5!important;
# # }
# div[data-testid="stMetric"] {
#     background:FF6800 !;
#     padding: 15px;
#     border-radius: 12px;
# }
# div[data-testid="stMetric"] label,
# div[data-testid="stMetric"] [data-testid="stMetricValue"] {
#     color: #FF6800 !important;
# }
# </style>
# """, unsafe_allow_html=True)


# ---------------- QUESTION BANK ----------------
# Format: subject, question, options, correct option index

QUESTIONS = [
    (
        "3D Pen",
        "What does a 3D pen use to create objects?",
        ["Liquid ink", "Melted plastic filament", "Water", "Paper"],
        1
    ),
    (
        "3D Pen",
        "Which material is commonly used in a 3D pen?",
        ["PLA filament", "Wooden sticks", "Cotton", "Glass"],
        0
    ),
    (
        "3D Pen",
        "What can you create using a 3D pen?",
        ["Only photographs", "3D shapes and models", "Only documents", "Only sounds"],
        1
    ),
    (
        "3D Printer",
        "What is the main purpose of a 3D printer?",
        ["Print 3D objects", "Play music", "Take photographs", "Connect to Wi-Fi"],
        0
    ),
    (
        "3D Printer",
        "What is the material commonly used in FDM 3D printing?",
        ["Filament", "Ink cartridge", "Water", "Paper"],
        0
    ),
    (
        "3D Printer",
        "What does STL commonly represent in 3D printing?",
        ["A 3D model file format", "A battery type", "A motor", "A programming language"],
        0
    ),
    (
        "Robotics",
        "What is a robot?",
        ["A type of food", "A programmable machine", "A notebook", "A paintbrush"],
        1
    ),
    (
        "Robotics",
        "Which component helps a robot move?",
        ["Motor", "Speaker only", "Paper", "Ink"],
        0
    ),
    (
        "Robotics",
        "What does a sensor help a robot do?",
        ["Detect information from its surroundings", "Print a book", "Make food", "Store water"],
        0
    ),
    (
        "Arduino",
        "What is Arduino used for?",
        ["Electronics and programming projects", "Cooking", "Drawing only", "Photography only"],
        0
    ),
    (
        "Arduino",
        "Which function runs once when an Arduino starts?",
        ["loop()", "setup()", "repeat()", "start()"],
        1
    ),
    (
        "Arduino",
        "Which component can produce sound in an Arduino project?",
        ["Buzzer", "LED", "Resistor", "Switch only"],
        0
    ),
    (
        "Python",
        "Which keyword is used to define a function in Python?",
        ["function", "define", "def", "make"],
        2
    ),
    (
        "Python",
        "Which symbol is used for comments in Python?",
        ["//", "#", "/*", "$"],
        1
    ),
    (
        "Artificial Intelligence",
        "What does AI stand for?",
        ["Automatic Internet", "Artificial Intelligence", "Advanced Input", "Applied Interface"],
        1
    ),
    (
        "Artificial Intelligence",
        "Which task can AI help a computer perform?",
        ["Recognizing images", "Growing physical plants by itself", "Turning paper into metal", "Charging a battery without power"],
        0
    ),
    (
        "Drones",
        "What helps a drone stay in the air?",
        ["Propellers", "Wheels only", "Paper wings", "A keyboard"],
        0
    ),
    (
        "Drones",
        "What is a common use of drones?",
        ["Aerial photography", "Printing notebooks", "Making plastic filament", "Typing code"],
        0
    ),
    (
        "Virtual Reality",
        "What does VR stand for?",
        ["Virtual Reality", "Visual Robot", "Video Recording", "Variable Resistance"],
        0
    ),
    (
        "Computer Vision",
        "What does computer vision help a computer do?",
        ["Understand images and videos", "Cook food", "Print paper", "Charge a phone"],
        0
    )
]


# ---------------- GAME PROCESSOR ----------------

class BalloonGame:

    def __init__(self):

        self.detector = HandDetector(
            detectionCon=0.8,
            maxHands=1
        )

        self.lock = threading.Lock()

        self.score = 0
        self.balloons_popped = 0
        self.questions_answered = 0
        self.correct_answers = 0

        self.speed = 5
        self.game_time = 60
        self.start_time = time.time()
        self.session_id = str(uuid.uuid4())

        self.active_seconds = 0
        self.last_frame_time = None

        self.balloon_x = 300
        self.balloon_y = 600
        self.balloon_radius = 40

        self.pending_question = None
        self.question_number = 0
        self.game_over = False

        self.subject_stats = {}

    def reset_balloon(self, width, height):

        self.balloon_x = random.randint(70, width - 70)
        self.balloon_y = height + 50

    def recv(self, frame):

        img = frame.to_ndarray(format="bgr24")
        img = cv2.flip(img, 1)

        height, width, _ = img.shape

        hands, img = self.detector.findHands(
            img,
            flipType=False
        )

        with self.lock:

            now = time.time()

            if self.last_frame_time is not None:
                elapsed = min(now - self.last_frame_time, 0.5)

                if not self.game_over:
                    self.active_seconds += elapsed

            self.last_frame_time = now

            remaining = max(
                0,
                int(self.game_time - (now - self.start_time))
            )

            if remaining <= 0:
                self.game_over = True

            # Move balloon only when no question is waiting
            if not self.game_over and self.pending_question is None:

                self.balloon_y -= self.speed

                if self.balloon_y < -50:
                    self.reset_balloon(width, height)

                # Index fingertip collision
                if hands:

                    hand = hands[0]
                    x, y = hand["lmList"][8][0:2]

                    distance = math.sqrt(
                        (x - self.balloon_x) ** 2 +
                        (y - self.balloon_y) ** 2
                    )

                    if distance < self.balloon_radius + 15:

                        self.score += 5
                        self.balloons_popped += 1

                        self.speed = min(self.speed + 1, 15)

                        question = random.choice(QUESTIONS)

                        self.question_number += 1

                        self.pending_question = {
                            "id": self.question_number,
                            "subject": question[0],
                            "question": question[1],
                            "options": question[2],
                            "answer": question[3]
                        }

                        self.reset_balloon(width, height)

            # Draw balloon
            if not self.game_over and self.pending_question is None:

                cv2.circle(
                    img,
                    (self.balloon_x, self.balloon_y),
                    self.balloon_radius,
                    (0, 100, 255),
                    -1
                )

                cv2.circle(
                    img,
                    (self.balloon_x, self.balloon_y),
                    self.balloon_radius,
                    (255, 255, 255),
                    3
                )

                cv2.line(
                    img,
                    (self.balloon_x, self.balloon_y + 40),
                    (self.balloon_x, self.balloon_y + 75),
                    (255, 255, 255),
                    2
                )

            # Webcam score and timer
            cv2.putText(
                img,
                f"Score: {self.score}",
                (25, 45),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 255),
                2
            )

            cv2.putText(
                img,
                f"Time: {remaining}",
                (25, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                2
            )

            if self.pending_question is not None:
                cv2.putText(
                    img,
                    "Answer the question on screen!",
                    (25, 140),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

            if self.game_over:
                cv2.putText(
                    img,
                    "GAME OVER!",
                    (width // 2 - 180, height // 2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.8,
                    (0, 0, 255),
                    4
                )

        return frame.from_ndarray(img, format="bgr24")

    def get_stats(self):

        with self.lock:

            remaining = max(
                0,
                int(self.game_time - (time.time() - self.start_time))
            )

            return {
                "score": self.score,
                "balloons": self.balloons_popped,
                "questions": self.questions_answered,
                "correct": self.correct_answers,
                "active_seconds": round(self.active_seconds),
                "remaining": remaining,
                "game_over": self.game_over,
                "pending": dict(self.pending_question)
                if self.pending_question else None,
                "subjects": {
                    key: dict(value)
                    for key, value in self.subject_stats.items()
                },
                "session_id": self.session_id
            }

    def answer_question(self, selected_option):

        with self.lock:

            if self.pending_question is None:
                return None

            question = self.pending_question

            correct = (
                selected_option == question["answer"]
            )

            self.questions_answered += 1

            subject = question["subject"]

            if subject not in self.subject_stats:
                self.subject_stats[subject] = {
                    "attempted": 0,
                    "correct": 0
                }

            self.subject_stats[subject]["attempted"] += 1

            if correct:
                self.score += 10
                self.correct_answers += 1
                self.subject_stats[subject]["correct"] += 1

            self.pending_question = None

            return {
                "correct": correct,
                "correct_answer": question["options"][question["answer"]]
            }


# ---------------- STUDENT DETAILS ----------------
st.markdown("""
<style>
.navbar {
    background-color: white;
    color: black;
    padding: 30px 35px;
    border: 3px solid black;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 25px;
    min-height: 150px;
    box-shadow: 0px 5px 15px rgba(0,0,0,0.3);
}

.navbar h1 {
    color: black !important;
    font-size: 40px !important;
    font-weight: 900;
    margin: 0;
    letter-spacing: 1px;
}

.navbar p {
    color: #800080 !important;
    font-size: 19px !important;
    font-weight: 600;
    line-height: 1.8;
    margin-top: 15px;
    margin-bottom: 0;
}
</style>

<div class="navbar">
    <h1>➤ STEM BALLOON CHALLENGE ➤</h1>
    <p>
        Pop balloons, answer questions and become a STEM Champion!
        <br>
        Learn about 3D printing, robotics, Arduino, coding, AI, drones and more.
    </p>
</div>
""", unsafe_allow_html=True)
# st.title("➤ STEM BALLOON CHALLENGE")

# st.markdown("""
# ### Pop balloons, answer questions and become a STEM Champion!

# Learn about 3D printing, robotics, Arduino, coding, AI, drones and more.
# """)

if "saved_reports" not in st.session_state:
    st.session_state.saved_reports = []

if "student_name" not in st.session_state:
    st.session_state.student_name = ""

st.subheader("🫵🏻Student Details")

student_name = st.text_input(
    "Enter student name",
    value=st.session_state.student_name,
    placeholder="Enter your name"
)

st.session_state.student_name = student_name.strip()

st.info(
    "Pop a balloon with your index finger. "
    "A STEM question will appear after every pop."
)

st.divider()


# ---------------- WEBCAM GAME ----------------

# if student_name:

#     st.subheader("🎮 Play the Game")

#     ctx = webrtc_streamer(
#         key="stem-balloon-game",
#         video_processor_factory=BalloonGame,
#         media_stream_constraints={
#             "video": True,
#             "audio": False
#         },
#         async_processing=True
#     )

#     if ctx.state.playing:
#         st_autorefresh(
#             interval=1000,
#             key="stem-refresh"
#         )

#     if ctx.video_processor:

#         processor = ctx.video_processor
#         stats = processor.get_stats()

#         # Live game metrics
#         st.subheader("🏆 Live Performance")

#         c1, c2, c3, c4 = st.columns(4)

#         c1.metric("Points", stats["score"])
#         c2.metric("Balloons", stats["balloons"])
#         c3.metric("Questions", stats["questions"])
#         c4.metric("Time left", f'{stats["remaining"]} sec')

#         # Show question after balloon pop
#         pending = stats["pending"]

#         if pending:

#             st.divider()
#             st.subheader("🧠 Balloon popped! Answer this question.")

#             st.caption(f"Subject: {pending['subject']}")

#             st.markdown(f"### {pending['question']}")

#             with st.form(
#                 key=f"question_form_{pending['id']}"
#             ):

#                 selected = st.radio(
#                     "Choose your answer:",
#                     options=list(range(len(pending["options"]))),
#                     format_func=lambda x: pending["options"][x]
#                 )

#                 submitted = st.form_submit_button(
#                     "Submit Answer"
#                 )

#                 if submitted:

#                     result = processor.answer_question(selected)

#                     if result and result["correct"]:
#                         st.success(
#                             "Correct! You earned 10 extra points! 🌟"
#                         )
#                     elif result:
#                         st.error(
#                             "Not quite! Correct answer: "
#                             + result["correct_answer"]
#                         )

#                     st.rerun()

#         # Performance report
#         st.divider()
#         st.subheader("📊 Student Analysis Report")

#         minutes = stats["active_seconds"] // 60
#         seconds = stats["active_seconds"] % 60

#         r1, r2, r3 = st.columns(3)

#         r1.metric(
#             "Active Time",
#             f"{minutes:02d}:{seconds:02d}"
#         )

#         r2.metric(
#             "Correct Answers",
#             stats["correct"]
#         )

#         accuracy = (
#             stats["correct"] / stats["questions"] * 100
#             if stats["questions"] > 0 else 0
#         )

#         r3.metric(
#             "Quiz Accuracy",
#             f"{accuracy:.1f}%"
#         )

#         st.markdown("### Subject-wise Performance")

#         if stats["subjects"]:

#             subject_rows = []

#             for subject, values in stats["subjects"].items():

#                 attempted = values["attempted"]
#                 correct = values["correct"]

#                 subject_rows.append({
#                     "Subject": subject,
#                     "Attempted": attempted,
#                     "Correct": correct,
#                     "Incorrect": attempted - correct,
#                     "Accuracy (%)": round(
#                         correct / attempted * 100, 1
#                     ) if attempted else 0
#                 })

#             subject_df = pd.DataFrame(subject_rows)

#             st.dataframe(
#                 subject_df,
#                 use_container_width=True,
#                 hide_index=True
#             )

#             st.bar_chart(
#                 subject_df.set_index("Subject")["Correct"]
#             )

#         else:
#             st.info(
#                 "Your subject-wise report will appear after "
#                 "you answer your first question."
#             )

#         # Save report
#         if stats["game_over"]:

#             st.success(
#                 f"Game completed! Final score: {stats['score']} points."
#             )

#             if st.button("💾 Save Student Report"):

#                 report = {
#                     "Student": student_name,
#                     "Session ID": stats["session_id"],
#                     "Score": stats["score"],
#                     "Balloons Popped": stats["balloons"],
#                     "Questions Attempted": stats["questions"],
#                     "Correct Answers": stats["correct"],
#                     "Incorrect Answers": (
#                         stats["questions"] - stats["correct"]
#                     ),
#                     "Active Time (seconds)": stats["active_seconds"],
#                     "Quiz Accuracy (%)": round(accuracy, 1)
#                 }

#                 # Add subject results to the saved report
#                 for subject, values in stats["subjects"].items():
#                     report[f"{subject} Correct"] = values["correct"]
#                     report[f"{subject} Attempted"] = values["attempted"]

#                 existing = [
#                     item["Session ID"]
#                     for item in st.session_state.saved_reports
#                 ]

#                 if stats["session_id"] not in existing:
#                     st.session_state.saved_reports.append(report)

#                 st.success("Student report saved in this app session!")

# else:
#     st.warning("Please enter the student's name before starting the game.")


# # ---------------- DOWNLOAD REPORTS ----------------

# st.divider()
# st.subheader("🤞Student Reports 🤞")

# if st.session_state.saved_reports:

#     report_df = pd.DataFrame(
#         st.session_state.saved_reports
#     )

#     st.dataframe(
#         report_df,
#         use_container_width=True,
#         hide_index=True
#     )

#     csv = report_df.to_csv(index=False).encode("utf-8")

#     st.download_button(
#         label="⬇️ Download All Student Reports (CSV)",
#         data=csv,
#         file_name="STEM_Student_Reports.csv",
#         mime="text/csv"
#     )

# else:
#     st.info("Completed and saved student reports will appear here.")


# # ---------------- LEARNING SUBJECTS ----------------

# st.divider()
# st.subheader("🎀 Learning Areas 🎀")

# subjects = [
#     "3D Pen",
#     "3D Printer",
#     "Robotics",
#     "Arduino",
#     "Python Programming",
#     "Artificial Intelligence",
#     "Drones",
#     "Virtual Reality",
#     "Computer Vision",
#     "Hand Tracking"
# ]

# cols = st.columns(5)

# for i, subject in enumerate(subjects):
#     with cols[i % 5]:
#         st.markdown(f"**{subject}**")

# st.caption(
#     "STEM Balloon Challenge | Python | Streamlit | OpenCV | "
#     "CVZone | MediaPipe"
# )



# ==========================================
# GAME SECTION
# ==========================================

if student_name:

    st.subheader("🎮 Play the Game")

    # TWO EQUAL COLUMNS
    left_side, right_side = st.columns(
        [1, 1],
        gap="large"
    )

    # ======================================
    # LEFT SIDE - CAMERA
    # ======================================

    with left_side:

        st.markdown("## 🎈 BALLOON GAME")

        st.caption(
            "Move your hand and pop the balloons!"
        )

        ctx = webrtc_streamer(
            key="stem-balloon-game",
            video_processor_factory=BalloonGame,
            media_stream_constraints={
                "video": True,
                "audio": False
            },
      
               rtc_configuration={
              "iceServers": get_ice_servers()
          },
            async_processing=True
        )

        if ctx.state.playing:

            st_autorefresh(
                interval=1000,
                key="stem-refresh"
            )

    # ======================================
    # RIGHT SIDE - STEM QUIZ
    # ======================================

    with right_side:

        st.markdown("## 🧠 STEM QUIZ")

        if ctx.video_processor:

            processor = ctx.video_processor
            stats = processor.get_stats()

            # LIVE GAME METRICS

            c1, c2 = st.columns(2)

            c1.metric(
                "⭐ Points",
                stats["score"]
            )

            c2.metric(
                "🎈 Balloons",
                stats["balloons"]
            )

            c3, c4 = st.columns(2)

            c3.metric(
                "📝 Questions",
                stats["questions"]
            )

            c4.metric(
                "⏱️ Time Left",
                f'{stats["remaining"]} sec'
            )

            st.divider()

            # QUESTION AFTER BALLOON POP

            pending = stats["pending"]

            if pending:

                st.subheader(
                    "🎯 Balloon popped! Answer this question."
                )

                st.info(
                    f"Subject: {pending['subject']}"
                )

                st.markdown(
                    f"### {pending['question']}"
                )

                with st.form(
                    key=f"question_form_{pending['id']}"
                ):

                    selected = st.radio(
                        "Choose your answer:",
                        options=list(
                            range(len(pending["options"]))
                        ),
                        format_func=lambda x:
                            pending["options"][x]
                    )

                    submitted = st.form_submit_button(
                        "🚀 Submit Answer",
                        use_container_width=True
                    )

                    if submitted:

                        result = processor.answer_question(
                            selected
                        )

                        if result and result["correct"]:

                            st.success(
                                "Correct! You earned 10 extra points! 🌟"
                            )

                        elif result:

                            st.error(
                                "Not quite! Correct answer: "
                                + result["correct_answer"]
                            )

                        st.rerun()

            else:

                st.info(
                    "🎈 Pop a balloon to unlock your next question!"
                )

        else:

            st.info(
                "Connect your camera to start the game."
            )

    # ======================================
    # STUDENT ANALYSIS - FULL WIDTH
    # ======================================

    if ctx.video_processor:

        st.divider()

        processor = ctx.video_processor
        stats = processor.get_stats()

        st.markdown(
            "## 📊 STUDENT ANALYSIS REPORT"
        )

        minutes = stats["active_seconds"] // 60
        seconds = stats["active_seconds"] % 60

        accuracy = (
            stats["correct"] / stats["questions"] * 100
            if stats["questions"] > 0 else 0
        )

        r1, r2, r3, r4 = st.columns(4)

        r1.metric(
            "⏱️ Active Time",
            f"{minutes:02d}:{seconds:02d}"
        )

        r2.metric(
            "⭐ Total Points",
            stats["score"]
        )

        r3.metric(
            "✅ Correct Answers",
            stats["correct"]
        )

        r4.metric(
            "🎯 Quiz Accuracy",
            f"{accuracy:.1f}%"
        )

        # SUBJECT-WISE PERFORMANCE

        st.markdown(
            "### 📚 Subject-wise Performance"
        )

        if stats["subjects"]:

            subject_rows = []

            for subject, values in stats["subjects"].items():

                attempted = values["attempted"]
                correct = values["correct"]

                subject_rows.append({

                    "Subject": subject,

                    "Attempted": attempted,

                    "Correct": correct,

                    "Incorrect": attempted - correct,

                    "Accuracy (%)": round(
                        correct / attempted * 100, 1
                    ) if attempted else 0

                })

            subject_df = pd.DataFrame(subject_rows)

            st.dataframe(
                subject_df,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("#### 📈 Correct Answers by Subject")

            st.bar_chart(
                subject_df.set_index("Subject")["Correct"]
            )

        else:

            st.info(
                "Your subject-wise report will appear "
                "after you answer your first question."
            )

        # ==================================
        # SAVE STUDENT REPORT
        # ==================================

        if stats["game_over"]:

            st.success(
                f"🎉 Game completed! Final score: "
                f"{stats['score']} points."
            )
        if stats["game_over"]:

           st.divider()

    # GAME OVER SCREEN
    


    if st.button(
                "💾 Save Student Report"
            ):

                report = {

                    "Student": student_name,

                    "Session ID": stats["session_id"],

                    "Score": stats["score"],

                    "Balloons Popped": stats["balloons"],

                    "Questions Attempted": stats["questions"],

                    "Correct Answers": stats["correct"],

                    "Incorrect Answers": (
                        stats["questions"] - stats["correct"]
                    ),

                    "Active Time (seconds)": stats["active_seconds"],

                    "Quiz Accuracy (%)": round(
                        accuracy, 1
                    )

                }

                # SUBJECT-WISE RESULTS

                for subject, values in stats["subjects"].items():

                    report[f"{subject} Correct"] = (
                        values["correct"]
                    )

                    report[f"{subject} Attempted"] = (
                        values["attempted"]
                    )

                existing = [
                    item["Session ID"]
                    for item in st.session_state.saved_reports
                ]

                if stats["session_id"] not in existing:

                    st.session_state.saved_reports.append(
                        report
                    )

                st.success(
                    "Student report saved successfully!"
                )

else:

    st.warning(
        "Please enter the student's name before starting the game."
    )


# ==========================================
# STUDENT REPORTS - FULL WIDTH
# ==========================================

st.divider()

st.subheader("📋 Student Reports")

if st.session_state.saved_reports:

    report_df = pd.DataFrame(
        st.session_state.saved_reports
    )

    st.dataframe(
        report_df,
        use_container_width=True,
        hide_index=True
    )

    csv = report_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download All Student Reports (CSV)",
        data=csv,
        file_name="STEM_Student_Reports.csv",
        mime="text/csv"
    )

else:

    st.info(
        "Completed and saved student reports will appear here."
    )


# ==========================================
# LEARNING AREAS - FULL WIDTH
# ==========================================




# ==========================================
# FOOTER
# ==========================================

st.caption(
    "STEM Balloon Challenge | Python | Streamlit | "
    "OpenCV | CVZone | MediaPipe"
)


# ==================================
# LEARNING AREAS - FULL WIDTH
# ==================================



st.subheader("🎀 Learning Areas")

subjects = [
    "3D Pen",
    "3D Printer",
    "Robotics",
    "Arduino",
    "Python Programming",
    "Artificial Intelligence",
    "Drones",
    "Virtual Reality",
    "Computer Vision",
    "Hand Tracking"
]

cols = st.columns(5)

for i, subject in enumerate(subjects):

    with cols[i % 5]:

        st.markdown(
            f"""
            <div style="
                background: white;
                color: black;
                padding: 15px;
                border: 2px solid black;
                border-radius: 12px;
                text-align: center;
                margin-bottom: 12px;
                font-weight: bold;
            ">
                {subject}
            </div>
            """,
            unsafe_allow_html=True
        )

st.markdown("""
<div style="
    border: 2px solid white;
    background-color: black;
    color: white;
    padding: 12px 20px;
    border-radius: 10px;
    text-align: center;
    font-size: 15px;
    font-weight: bold;
    margin: 10px auto;
    width: fit-content;
">
    STEM Balloon Challenge | Python | Streamlit | OpenCV |
    CVZone | MediaPipe
</div>
""", unsafe_allow_html=True)
