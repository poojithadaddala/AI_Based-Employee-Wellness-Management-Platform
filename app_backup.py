
import streamlit as st
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


st.set_page_config(
    page_title="MoodMentor",
    page_icon="M",
    layout="centered"
)


# Keep track of the current page and previous results
if "page" not in st.session_state:
    st.session_state.page = "Home"

if "original_text" not in st.session_state:
    st.session_state.original_text = ""

if "words" not in st.session_state:
    st.session_state.words = []

if "filtered_words" not in st.session_state:
    st.session_state.filtered_words = []

if "cleaned_words" not in st.session_state:
    st.session_state.cleaned_words = []


# Basic page styling
st.markdown("""
<style>
.stApp {
    background-color: #FFFFFF;
    color: #252525;
}

h1, h2, h3 {
    color: #243B53;
}

p {
    color: #444444;
}

.stButton > button {
    background-color: #315D8A;
    color: white;
    border: 1px solid #315D8A;
    border-radius: 5px;
    padding: 8px 18px;
}

.stButton > button:hover {
    background-color: #24466A;
    color: white;
    border-color: #24466A;
}

.stTextInput input,
.stTextArea textarea {
    background-color: #FFFFFF;
    color: #252525;
    border: 1px solid #C9D2DC;
    border-radius: 5px;
}

.stCaption {
    color: #666666;
}
</style>
""", unsafe_allow_html=True)


# Text preprocessing
def preprocess_text(text):
    words = word_tokenize(text.lower())

    stop_words = set(stopwords.words("english"))

    filtered_words = []
    for word in words:
        if word.isalpha() and word not in stop_words:
            filtered_words.append(word)

    lemmatizer = WordNetLemmatizer()

    cleaned_words = []
    for word in filtered_words:
        cleaned_words.append(lemmatizer.lemmatize(word))

    return words, filtered_words, cleaned_words


# Navigation
st.sidebar.title("MoodMentor")
st.sidebar.caption("Text Sentiment Analyzer")
st.sidebar.markdown("---")

if st.sidebar.button("Home", use_container_width=True):
    st.session_state.page = "Home"
    st.rerun()

if st.sidebar.button("Register", use_container_width=True):
    st.session_state.page = "Register"
    st.rerun()

if st.sidebar.button("Login", use_container_width=True):
    st.session_state.page = "Login"
    st.rerun()

if st.sidebar.button("Analyze Text", use_container_width=True):
    st.session_state.page = "Analyze"
    st.rerun()


# Home page
if st.session_state.page == "Home":

    st.title("MoodMentor")
    st.subheader("Understand the tone of your thoughts")

    st.write(
        "MoodMentor helps you explore the sentiment of text "
        "by identifying whether it is positive, negative, or neutral."
    )

    st.write(
        "Enter a short reflection, analyze the words, and view "
        "the sentiment scores. The results describe the text, "
        "not your overall mental health."
    )

    st.markdown("---")
    st.subheader("Features")

    st.markdown("**Text analysis**")
    st.write("Enter a sentence or a short paragraph for analysis.")

    st.markdown("**Sentiment results**")
    st.write("View positive, negative, neutral, and compound scores.")

    st.markdown("**Text preprocessing**")
    st.write(
        "View tokens, filtered words, and lemmatized words "
        "used during preprocessing."
    )

    st.markdown("---")

    if st.button("Start Analysis"):
        st.session_state.page = "Analyze"
        st.rerun()


# Registration page
elif st.session_state.page == "Register":

    st.title("Create an Account")
    st.write("Enter your details below.")

    name = st.text_input("Full name", key="register_name")
    email = st.text_input("Email address", key="register_email")
    password = st.text_input(
        "Password",
        type="password",
        key="register_password"
    )

    if st.button("Create Account"):

        if not name.strip() or not email.strip() or not password:
            st.warning("Please complete all the fields.")

        elif "@" not in email or "." not in email:
            st.warning("Please enter a valid email address.")

        else:
            st.info(
                "The form is working as a prototype, but account "
                "creation is not active yet. Database storage "
                "needs to be connected."
            )

    st.caption("Registration does not create a real account yet.")


# Login page
elif st.session_state.page == "Login":

    st.title("Login")
    st.write("Enter your account details.")

    email = st.text_input("Email address", key="login_email")
    password = st.text_input(
        "Password",
        type="password",
        key="login_password"
    )

    if st.button("Sign In"):

        if not email.strip() or not password:
            st.warning("Please enter your email and password.")

        else:
            st.info(
                "Login is not connected to an account database yet."
            )

    st.caption("Authentication will require database integration.")


# Text analysis page
elif st.session_state.page == "Analyze":

    st.title("Text Sentiment Analysis")

    st.write(
        "Enter a sentence or paragraph to check its sentiment."
    )

    user_text = st.text_area(
        "Your text",
        placeholder="Type your text here...",
        height=160,
        key="analysis_input"
    )

    if st.button("Analyze Text"):

        if not user_text.strip():
            st.warning("Please enter some text before analyzing.")

        else:
            analyzer = SentimentIntensityAnalyzer()
            scores = analyzer.polarity_scores(user_text)

            words, filtered_words, cleaned_words = preprocess_text(
                user_text
            )

            compound = scores["compound"]

            if compound >= 0.05:
                sentiment = "Positive"
                message = (
                    "The text expresses a positive sentiment."
                )

            elif compound <= -0.05:
                sentiment = "Negative"
                message = (
                    "The text expresses a negative sentiment."
                )

            else:
                sentiment = "Neutral"
                message = (
                    "The text expresses a neutral sentiment."
                )

            st.session_state.original_text = user_text
            st.session_state.words = words
            st.session_state.filtered_words = filtered_words
            st.session_state.cleaned_words = cleaned_words
            st.session_state.sentiment = sentiment
            st.session_state.message = message
            st.session_state.scores = scores
            st.session_state.page = "Result"

            st.rerun()


# Result page
elif st.session_state.page == "Result":

    st.title("Analysis Result")

    if "sentiment" in st.session_state:

        st.subheader(
            "Sentiment: " + st.session_state.sentiment
        )

        st.write(st.session_state.message)

        scores = st.session_state.scores

        col1, col2 = st.columns(2)

        col1.metric("Positive Score", f"{scores['pos']:.3f}")
        col2.metric("Negative Score", f"{scores['neg']:.3f}")

        col3, col4 = st.columns(2)

        col3.metric("Neutral Score", f"{scores['neu']:.3f}")
        col4.metric("Compound Score", f"{scores['compound']:.3f}")

        st.caption(
            "Sentiment scores estimate the tone of the submitted text. "
            "They are not a mental health diagnosis."
        )

        with st.expander("View Text Preprocessing"):

            st.write(
                "Original text:",
                st.session_state.original_text
            )

            st.write(
                "Tokens:",
                st.session_state.words
            )

            st.write(
                "After stop-word filtering:",
                st.session_state.filtered_words
            )

            st.write(
                "After lemmatization:",
                st.session_state.cleaned_words
            )

    else:
        st.write("No analysis results are available yet.")

    if st.button("Analyze Another Text"):
        st.session_state.page = "Analyze"
        st.rerun()

    if st.button("Back to Home"):
        st.session_state.page = "Home"
        st.rerun()


# Footer
st.markdown("---")
st.caption("MoodMentor | Text Sentiment Analysis")
