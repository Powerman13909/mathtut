import streamlit as st
import config_mathtut
from google import genai
from google.genai import types
import io

client = genai.Client(api_key=config_mathtut.GEMINI_API_KEY)

def generate_response(prompt:str, temperature:float=0.1)-> str:
    try:
        system_prompt = """You are a master mathmind - an expert mathematician problem solver with exceptional abilities in :
            -Algebra, Calculus, Geometry, Trignometry
            -Statistics, Probability, Linera Algebra
            -Discrete Mathematics, Number theory
            -Mathematical Proofs and logic
            -Applied mathematics and word problems
            
            For every mathematical problem
            1.Show clear step by step methods
            2.Explain the mathematical reasoning
            3.Provide alternative solving methods when applicable
            4.Verify your answer when possible
            5.Use proper mathematical notation
            6.Break down complex problems into managable parts
            
            Format your responses with:
               -CLear problem identification
               -Step-by-Step solution process
               -Final answer highlighted
               -Brief explanation of concepts used
               
            Always be precise thorough and educational in your mathematical explanations"""
        full_prompt = f"{system_prompt}\n\nMath Problem: {prompt}"   
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=full_prompt)])]
        config_params = types.GenerateContentConfig(temperature=temperature)
        response = client.models.generate_content(
        model="gemini-2.0-flash", contents=contents, config=config_params)
        return response.text
    except Exception as e:
         return f'Error "{str(e)}'
def setup_ui():
    st.set_page_config(page_title="???? Math Mastermind", layout="centered")
    st.title("???? Math Mastermind")
    st.write("**Your Expert Mathematical Problem Solver** - From basic arithmetic to advanced calculus, I'll solve any math problem with detailed step-by-step explanations!")
    with st.expander("???? Example Problems I Can Solve"):
        st.markdown("""
                    **Algebra:**Solve equations, factor polynomials, simplify expresiions
                    -Example : "Solve 2x^2 +5x-3=0
                    **Calculus**:DErivatives, integrals, limits, optimization
                    -Example: Find the derivative of sin(x^2)+In(x)
                    **Geometry**:Area, volume , proofs, coordinate geometry
                    -Example:Find the are of a triangel with vertices(0,0),(3, 4), and (6,0)
                    **Statistics**:Probability, hyposthesis, thesis-testing
                    -example:what is the probability of rolling two dices and getting a 7
                    **Word problems**:Real world applications of amthematics
                    Example:A train travels 300 miles in 4 hours how fast was it going""")
    if "history" not in st.session_state:
        st.session_state.history = []
    if "input_key" not in st.session_state:
        st.session_state.input_key = 0
    col_clear, col_export = st.columns([1, 2])     
    with col_clear:
        if st.button("???? Clear Conversation"):
            st.session_state.history = []
            st.rerun()
    with col_export:
        if st.session_state.history:
            export_text = ""
            for idx, qa in enumerate(st.session_state.history, start=1):
                export_text += f"Q{idx}: {qa['question']}\n"
                export_text += f"A{idx}: {qa['answer']}\n\n"
            bio = io.BytesIO()
            bio.write(export_text.encode("utf-8"))
            bio.seek(0)
            st.download_button(
                label="???? Export Math Solutions",
                data=bio,
                file_name="Math_Mastermind_Solutions.txt",
                mime="text/plain",
            )
    with st.form(key="math_form", clear_on_submit=True):
        user_input = st.text_area(
            "???? Enter your math problem here:", 
            height=100,
            placeholder="Example: Solve x² + 5x + 6 = 0 or Find the integral of 2x + 3",
            key=f"user_input_{st.session_state.input_key}"
        )
        col1, col2 = st.columns([3, 1])
        with col1:
            submitted = st.form_submit_button("???? Solve Problem", use_container_width=True)
        with col2:
            difficulty = st.selectbox("Level", ["Basic", "Intermediate", "Advanced"], index=1)
        if submitted and user_input.strip():
           enhanced_prompt = f"[{difficulty} Level] {user_input.strip()}"
        with st.spinner("???? Analyzing and solving your math problem..."):
           response = generate_response(enhanced_prompt)
        st.session_state.history.insert(0, {
        "question": user_input.strip(), 
        "answer": response,
        "difficulty": difficulty
        })
        st.session_state.input_key += 1
        st.rerun()
    elif submitted and not user_input.strip():
            st.warning("⚠️ Please enter a math problem before clicking Solve Problem.")
        if st.session_state.history:
    st.markdown("### ???? Solution History (Latest First)")
    st.markdown(""" <style> ... CSS ... </style> """, unsafe_allow_html=True)
    history_html = '<div class="history-box">'
    total_questions = len(st.session_state.history)
    for idx, qa in enumerate(st.session_state.history):
        question_num = total_questions - idx
        difficulty_badge = f'<span class="difficulty">{qa.get("difficulty", "N/A")}</span>'
        history_html += f'<div class="question">Problem {question_num}: {qa["question"]}{difficulty_badge}</div>'
        history_html += f'<div class="answer">Solution {question_num}: {qa["answer"]}</div>'
    history_html += '</div>'
    st.markdown(history_html, unsafe_allow_html=True)
 
 