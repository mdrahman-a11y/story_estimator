import streamlit as st
from estimate import estimate_effort
from dotenv import load_dotenv
import os

# Load API key from .env
load_dotenv()

# Load external CSS
def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# App configuration
st.set_page_config(
    page_title="Effort Estimator", 
    layout="centered",
    page_icon="📈",
    initial_sidebar_state="collapsed"
)

# Load custom styles
load_css('styles.css')

# Main header
st.markdown("""
<div class="main-header">
    <h1>📈 Effort Estimator</h1>
    <p>AI-powered story estimation using Fibonacci sequence</p>
</div>
""", unsafe_allow_html=True)

# Fibonacci sequence info
st.markdown("""
<div class="fibonacci-info">
    <div>🔢 <strong>Fibonacci Estimation Scale</strong></div>
    <div class="fibonacci-sequence">1 • 2 • 3 • 5 • 8 days</div>
    <div style="font-size: 0.9rem; margin-top: 0.5rem; opacity: 0.8;">
        Based on similar past stories for accurate estimation
    </div>
</div>
""", unsafe_allow_html=True)

# Input section
with st.container():
    st.markdown('<div class="input-section">', unsafe_allow_html=True)
    
    st.markdown("### 📝 Enter Your Story")
    story_input = st.text_area(
        "Describe your user story, feature, or task:",
        height=120,
        placeholder="e.g., Implement user login with email validation and password reset functionality...",
        help="Provide as much detail as possible for better estimation accuracy"
    )
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        estimate_button = st.button(
            "🚀 Estimate Effort", 
            type="primary",
            use_container_width=True
        )
    
    st.markdown('</div>', unsafe_allow_html=True)

# Button click handler
if estimate_button:
    if not story_input.strip():
        st.warning("⚠️ Please enter a story description to get an estimate.")
    else:
        with st.spinner("🔍 Analyzing similar stories and calculating effort..."):
            try:
                # Call estimation function
                effort, similar_docs, explanation = estimate_effort(story_input)

                # Show result in a prominent card
                st.markdown(f"""
                <div class="estimate-card">
                    <div style="font-size: 1.1rem; margin-bottom: 0.5rem;">Estimated Effort</div>
                    <h2>🎯 {effort} days</h2>
                    <div style="font-size: 0.9rem; opacity: 0.9;">Fibonacci-based estimation</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Show explanation
                st.markdown(f"""
                <div class="explanation-card">
                    <strong>📊 Estimation Details:</strong><br>
                    {explanation}
                </div>
                """, unsafe_allow_html=True)

                # Show top similar stories
                st.markdown("### 🔍 Similar Stories Found")
                st.markdown("*These past stories were used to calculate your estimate:*")
                
                for i, (doc, score) in enumerate(similar_docs, 1):
                    similarity_percentage = int(score * 100) if score <= 1 else int((2 - score) * 100)
                    
                    st.markdown(f"""
                    <div class="similar-story-card">
                        <div class="story-title">#{i} {doc.page_content}</div>
                        <div class="story-meta">
                            <span class="effort-badge">🕒 {doc.metadata['effort_days']} days</span>
                            <span class="similarity-badge">🔗 {similarity_percentage}% match</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"❌ **Error occurred:** {str(e)}")
                st.info("💡 **Troubleshooting tips:**\n- Check your internet connection\n- Verify API keys are configured\n- Try again in a few moments")

# Footer
st.markdown("---")
st.markdown("""
<div class="footer">
    <p>🤖 Powered by AI • Built with Streamlit • Using Fibonacci Estimation</p>
</div>
""", unsafe_allow_html=True)
