# 📘 QuizifyAI

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white&style=for-the-badge)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white&style=for-the-badge)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white&style=for-the-badge)
![Groq](https://img.shields.io/badge/LLM-Groq-F55036?style=for-the-badge)

An interactive **Streamlit app** powered by **LangChain** and **Groq LLMs** that helps students learn faster by turning PDF study material into:

* **Q\&A (Question–Answer pairs)**
* **MCQs (Multiple-Choice Questions)**
* **Flashcards**
* **Summaries**

Upload your PDF, select a mode, and generate high-quality study content instantly.

🌐 **[Live Demo](https://quizify-ai12.streamlit.app/)**

---

## 🚀 Features

* 📂 **Upload PDFs** and automatically split them into manageable chunks (long PDFs are sampled evenly to stay within Groq’s free limits).
* 🤖 **LLM-powered generation** using Groq’s `openai/gpt-oss-120b` model.
* 📝 **Modes Available**:

  * Q\&A pairs
  * MCQs with answers
  * Flashcards (concise one-line answers)
  * Summaries
* 🎚️ **Difficulty Levels**: Easy, Medium, Hard
* ⏱️ **Fast & Accurate** generation with duplicate removal and consolidation.

---

## 🛠️ Installation & Running

### 1. Clone the repo

```bash
git clone https://github.com/fns12/quizify_ai.git
cd quizify_ai
```

### 2. Create virtual environment & install dependencies

```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

### 3. Set up your Groq API key

1. Sign up at [Groq](https://console.groq.com/) and get your API key.
2. Create a `.env` file in the root folder:

```bash
echo "GROQ_API_KEY=your_api_key_here" > .env
```

### 4. Run the app

```bash
streamlit run main.py
```

---

## 🌐 Using the Live Demo

Try the deployed app here: **[Live Demo](https://quizify-ai12.streamlit.app/)**

If you deploy your own copy on Streamlit Cloud, add your **Groq API key** as a secret:

  1. Go to **Manage app** → click the **three dots (⋮)** → **Settings** → **Secrets**.
  2. Add your key in the following format:

     ```
     GROQ_API_KEY="your_api_key_here"
     ```
  3. Save and restart the app.

---

## ▶️ Usage

1. Upload a **PDF file**.
2. Choose a **mode** (QNA, MCQs, Flashcards, or Summary).
3. Select **difficulty** and number of questions.
4. Click **Generate** 🚀.
5. View and copy results directly.

---

## 📂 Project Structure

```
quizify_ai/
├── main.py            # Main Streamlit app
├── notebook/          # Development notebook
├── requirements.txt   # Python dependencies
└── README.md
```

---

## 📌 Example Outputs

### Q\&A

```
Q.1: What is machine learning?  
A: Machine learning is a field of AI focused on training algorithms to learn patterns from data.  

Q.2: Define supervised learning.  
A: Supervised learning is a type of ML where models are trained on labeled data.  
```

### MCQ

```
1. Which of the following is a supervised algorithm?  
   A) K-Means  
   B) Linear Regression ✅  
   C) PCA  
   D) Autoencoder  
```

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you’d like to change.

---

## 📜 License

MIT License
