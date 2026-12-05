# 🥗 NutriGuard AI
### AI-Powered Food Safety & Personalized Nutrition Assistant

NutriGuard AI is an AI-powered web application designed to help users make informed food choices by analyzing packaged food labels, identifying potential allergens, and providing personalized nutrition guidance.

Built using Python, Streamlit, and Google Gemini AI, the application combines AI-based food analysis with personalized health insights to support healthier food decisions.

---

## 📌 Project Overview

Understanding food labels and identifying potentially harmful ingredients can be challenging. NutriGuard AI simplifies this process by allowing users to upload food label images and receive AI-powered ingredient analysis, allergen alerts, and personalized recommendations.

The application also includes a BMI Calculator and an AI Food Assistant to provide additional nutrition-related guidance.

---

## ✨ Key Features

### 1. AI-Powered Food Scanner
- Upload packaged food label images.
- Extract ingredient and nutrition information using OCR.
- Analyze food ingredients using Google Gemini AI.
- Display food-related insights and potential concerns.

### 2. Allergen & Ingredient Alerts
- Identify potential allergens in food ingredients.
- Highlight ingredients that may require attention.
- Provide alerts based on the user's saved health profile.

### 3. Personalized Health Profile
- Create and manage a personal health profile.
- Add food allergies and dietary preferences.
- Include relevant health conditions for personalized food guidance.

### 4. Healthy Food Alternatives
- Get alternative food suggestions.
- Discover potentially healthier food choices.
- Receive recommendations based on dietary preferences.

### 5. AI Food Assistant
- Ask food and nutrition-related questions.
- Receive AI-generated responses using Google Gemini.
- Get personalized responses based on available health profile information.
- Supports English and Telugu interactions.

### 6. Voice-Based AI Assistant
- Interact with the AI Food Assistant using voice input.
- Receive food-related guidance through the assistant.
- Supports the selected language where available.

### 7. BMI Calculator
- Calculate Body Mass Index (BMI).
- Display BMI results and corresponding categories.
- Use BMI information as additional context for nutrition-related guidance.

### 8. Allergy Care
- Access general allergy-related information.
- View basic allergy care guidance.
- Find nearby clinics and hospitals.

### 9. Analysis History
- View previously saved food scan results.
- Manage and clear saved scan history.

### 10. English & Telugu Language Support
- Switch between English and Telugu.
- Access application content in the selected language.

---

## 📸 Application Screenshots

### 1. Main Dashboard – Login & Registration

The main interface of NutriGuard AI, where users can sign in or create an account to access the application.

![NutriGuard AI Main Dashboard](screenshots/main-dashboard.jpg)

### 2. Dashboard – After Sign In

The application dashboard displayed after successful login, providing access to various food safety and personalized nutrition features.

![NutriGuard AI Dashboard](screenshots/dashboard.jpg)

### 3. AI-Powered Food Label Scanner

Upload a packaged food label to extract ingredient information and view AI-powered food analysis and potential allergen alerts.

![NutriGuard AI Food Label Scanner](screenshots/food-scanner.jpg)

### 4. AI Food Assistant

Interact with the AI-powered food assistant to ask food and nutrition-related questions and receive helpful responses.

![NutriGuard AI Food Assistant](screenshots/ai-assistant.jpg)

### 5. BMI Calculator

Calculate Body Mass Index (BMI) and view the result with its corresponding category.

![NutriGuard AI BMI Calculator](screenshots/bmi-calculator.jpg)

---

## ⚙️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application development |
| Google Gemini AI | AI-powered food analysis and assistance |
| Google Gen AI SDK | Gemini API integration |
| Tesseract OCR | Text extraction from food labels |
| Pytesseract | Python integration for OCR |
| Pillow | Image processing |
| SQLite | User data and scan history storage |
| Pandas | Data handling |
| Python-dotenv | Environment variable management |
| HTML & CSS | User interface styling |

---

## 🔄 Application Workflow

1. User registers or logs in to the application.
2. User creates or updates their health profile.
3. User uploads a packaged food label image.
4. OCR extracts text from the uploaded image.
5. Google Gemini AI analyzes the available food information.
6. The application displays ingredient insights and potential allergen alerts.
7. Users can explore healthy alternatives and interact with the AI Food Assistant.
8. Users can also calculate BMI and access allergy care information.

---

## 🚀 Installation & Setup

Follow these steps to run NutriGuard AI locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Bhavyasri666/NutriGuard-AI.git
```

### Step 2: Navigate to the Project Folder

```bash
cd NutriGuard-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root directory and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace `your_gemini_api_key` with your actual API key.

**Important:** Never upload your `.env` file or API key to GitHub.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

---

## 🔐 Security & Privacy

- API keys are managed through environment variables.
- Sensitive configuration files should not be committed to GitHub.
- Users should provide accurate information when creating their health profiles.
- AI-generated food and nutrition information should be treated as general guidance, not a medical diagnosis.

---

## 🔮 Future Enhancements

- Improved food label recognition and extraction accuracy.
- Expanded personalized nutrition recommendations.
- Additional food safety analysis capabilities.
- Enhanced multilingual voice interactions.
- Improved user experience and application performance.

---

## ⚠️ Disclaimer

NutriGuard AI is an educational and informational application. Its AI-generated food and nutrition insights are not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare professional for medical concerns and severe allergic reactions.

---

## 👩‍💻 Project Information

**Project Name:** NutriGuard AI

**Category:** Artificial Intelligence / Generative AI / Food Safety

**Developed Using:** Python, Streamlit & Google Gemini AI

**GitHub Repository:**  
https://github.com/Bhavyasri666/NutriGuard-AI

---

### Made with ❤️ using Python and Generative AI