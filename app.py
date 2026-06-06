import streamlit as st
import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

# ==========================================
# 1. Page Configuration
# ==========================================
st.set_page_config(page_title="AI Sentiment Analyzer", page_icon="🧠", layout="centered")

st.title("🧠 Custom Sentiment Analyzer")
st.write("This app uses a fine-tuned DistilBERT Transformer model to predict the sentiment of your text.")

# ==========================================
# 2. Load the Model (Cached for Speed)
# ==========================================
# @st.cache_resource ensures the heavy model is only loaded into memory ONCE, 
# rather than every time the user clicks a button.
@st.cache_resource
def load_model():
    model_path = "./saved_sentiment_model"
    
    try:
        tokenizer = DistilBertTokenizer.from_pretrained(model_path)
        model = DistilBertForSequenceClassification.from_pretrained(model_path)
        return tokenizer, model
    except Exception as e:
        st.error(f"Error loading model. Did you run train_model.py first? Details: {e}")
        return None, None

tokenizer, model = load_model()

# ==========================================
# 3. The User Interface
# ==========================================
user_input = st.text_area("Enter your text here:", height=150, placeholder="e.g., I had a wonderful day today!")

if st.button("Analyze Sentiment", type="primary"):
    if not user_input.strip():
        st.warning("Please enter some text to analyze.")
    elif model is None:
        st.error("Model failed to load. Cannot run inference.")
    else:
        with st.spinner("Analyzing text using Transformer Attention..."):
            
            # --- INFERENCE PIPELINE ---
            # 1. Tokenize the input text
            inputs = tokenizer(user_input, return_tensors="pt", truncation=True, padding=True, max_length=128)
            
            # 2. Put model in Evaluation mode (turns off training features like dropout)
            model.eval()
            
            # 3. Run the forward pass without tracking gradients (saves memory)
            with torch.no_grad():
                outputs = model(**inputs)
                
            # 4. Get the raw scores (logits) and apply Softmax for probabilities
            logits = outputs.logits
            probabilities = torch.nn.functional.softmax(logits, dim=1)[0]
            
            # 5. Extract the results
            negative_prob = probabilities[0].item()
            positive_prob = probabilities[1].item()
            
            # 6. Display the results in the UI
            if positive_prob > negative_prob:
                st.success(f"### Result: POSITIVE 😊")
                st.write(f"**Confidence:** {positive_prob * 100:.2f}%")
            else:
                st.error(f"### Result: NEGATIVE 😡")
                st.write(f"**Confidence:** {negative_prob * 100:.2f}%")
            
            # Show a progress bar for visual flair
            st.write("---")
            st.write("Confidence Breakdown:")
            col1, col2 = st.columns(2)
            with col1:
                st.write("Positive Score")
                st.progress(positive_prob)
            with col2:
                st.write("Negative Score")
                st.progress(negative_prob)