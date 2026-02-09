# Naukri Job Application Agent 🚀

An automated job application agent that uses **Playwright** for browser automation and **Google Gemini AI** to intelligently search for and apply to jobs on Naukri.com.

## ✨ Features

- **Automated Login**: Handles login flow, including waiting for manual OTP/Captcha entry.
- **Intelligent Filtering**: Automatically skips jobs that redirect to external company sites ("Apply on company site").
- **AI Job Analysis**: Uses Google Gemini to analyze job descriptions and determine if they match your experience and keywords.
- **Smart Application**: Automatically clicks the "Apply" button for internal Naukri jobs.
- **Safe Mode**: Designed to be run in non-headless mode so you can monitor the application process.

## 🛠️ Tech Stack

- **Python**: Core logic.
- **Playwright**: Browser automation.
- **Google Generative AI (Gemini)**: Intelligent job matching and screening.
- **python-dotenv**: Configuration management.

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- A Google AI Studio API Key (Gemini)
- A Naukri.com account

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/mujahid027/naukri_Job_agent.git
   cd naukri_Job_agent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**:
   ```bash
   npx playwright install chromium
   ```

### Configuration

1. Copy the `.env.example` file to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Fill in your credentials and preferences in the `.env` file:
   ```env
   NAUKRI_EMAIL=your_email@example.com
   NAUKRI_PASSWORD=your_password
   GEMINI_API_KEY=your_gemini_api_key
   KEYWORDS=Python Developer
   LOCATION=Hyderabad
   EXPERIENCE=2
   ```

## 📖 Usage

Run the agent with:
```bash
python naukri_agent.py
```

### Note on Safety
The script runs in **non-headless** mode. If Naukri prompts for an OTP or Captcha, you can solve it manually in the browser window, and the script will continue once it detects the dashboard.

## ⚠️ Disclaimer

<<<<<<< HEAD
This tool is for educational purposes only. Automating job applications may violate the Terms of Service of Naukri.com. Use it responsibly and at your own risk. The authors are not responsible for any account bans or consequences resulting from the use of this software.

## 📄 License

MIT
=======
>>>>>>> 0014a558570b0f08bb3ebca4bb58ca6877ec1fac
