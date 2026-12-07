import streamlit as st
from groq import Groq
import json

# Page settings
st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="🧠",
    layout="centered"
)

# App heading
st.title("🧠 AI Quiz Generator")
st.write("Generate quizzes instantly with Artificial Intelligence!")

st.divider()

# User inputs
topic = st.text_input(
    "Enter your quiz topic",
    placeholder="Example: Python Programming"
)

difficulty = st.selectbox(
    "Select difficulty",
    ["Easy", "Medium", "Hard"]
)

num_questions = st.slider(
    "Number of questions",
    min_value=3,
    max_value=15,
    value=5
)

# Generate button
if st.button("✨ Generate Quiz", use_container_width=True):

    if not topic.strip():
        st.warning("Please enter a topic first.")

    else:
        try:
            # Connect to Groq
            client = Groq(
                api_key=st.secrets["GROQ_API_KEY"]
            )

            # AI prompt
            prompt = f"""
            Create {num_questions} multiple-choice questions
            about {topic}.

            Difficulty: {difficulty}

            Return ONLY valid JSON in this format:

            {{
                "questions": [
                    {{
                        "question": "Question text",
                        "options": [
                            "Option A",
                            "Option B",
                            "Option C",
                            "Option D"
                        ],
                        "answer": "Option A",
                        "explanation": "Short explanation"
                    }}
                ]
            }}

            Make sure every answer is correct.
            """

            with st.spinner("AI is generating your quiz..."):

                response = client.chat.completions.create(
                    model=model="openai/gpt-oss-120b",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    temperature=0.5
                )

                result = response.choices[0].message.content

                quiz_data = json.loads(result)

            # Store quiz
            st.session_state.quiz = quiz_data
            st.session_state.answers = {}

            st.success("Your quiz is ready!")

        except Exception as e:
            st.error("Something went wrong. Please try again.")
            st.caption(str(e))

# Display quiz
if "quiz" in st.session_state:

    st.divider()
    st.header("📝 Your Quiz")

    for i, question in enumerate(
        st.session_state.quiz["questions"]
    ):

        st.subheader(
            f"Question {i + 1}"
        )

        st.write(question["question"])

        selected = st.radio(
            "Choose your answer:",
            question["options"],
            key=f"question_{i}",
            index=None
        )

        st.session_state.answers[i] = selected

    # Submit quiz
    if st.button("Submit Quiz", use_container_width=True):

        score = 0
        total = len(st.session_state.quiz["questions"])

        for i, question in enumerate(
            st.session_state.quiz["questions"]
        ):

            if (
                st.session_state.answers.get(i)
                == question["answer"]
            ):
                score += 1

        st.divider()
        st.header("🎉 Quiz Results")

        st.metric(
            "Your Score",
            f"{score} / {total}"
        )

        st.write(
            f"You scored {(score / total) * 100:.1f}%"
        )

        for i, question in enumerate(
            st.session_state.quiz["questions"]
        ):

            user_answer = st.session_state.answers.get(i)

            if user_answer == question["answer"]:
                st.success(f"Question {i + 1}: Correct!")

            else:
                st.error(
                    f"Question {i + 1}: Incorrect. "
                    f"Correct answer: {question['answer']}"
                )

            st.info(question["explanation"])
