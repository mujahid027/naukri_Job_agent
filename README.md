# Naukri Job Application Agent 🚀

An automated job application agent that uses **Playwright** for browser automation and **Google Gemini AI** to intelligently analyze job descriptions and apply to matching roles on Naukri.com.

## ✨ Features

- **Automated Login**: Handles Naukri login (with manual bypass for OTP/Captcha).
- **Intelligent Job Analysis**: Uses Gemini AI (Flash) to read job descriptions and decide if they fit your profile.
- **Auto-Filtering**: Automatically skips jobs that require external applications ("Apply on Company Site").
- **Smart Applying**: Automatically clicks the "Apply" button for internal Naukri jobs.
- **Headless/Non-Headless Support**: Runs in non-headless mode so you can monitor the progress and handle manual checks.

## 🛠️ Tech Stack

- **Python**
- **Playwright** (Browser Automation)
- **Google Generative AI (Gemini)** (Job Analysis)
- **Python-dotenv** (Configuration Management)

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.8+
- A Google AI Studio API Key (for Gemini)

### 2. Installation

Clone the repository:
```bash
git clone https://github.com/mujahid027/naukri_Job_agent.git
cd naukri_Job_agent
```

Install dependencies:
```bash
pip install -r requirements.txt
npx playwright install chromium
```

### 3. Configuration

1. Create a `.env` file from the provided example:
   ```bash
   cp .env.example .env
   ```
2. Fill in your credentials in `.env`:
   ```env
   NAUKRI_EMAIL=your_email@example.com
   NAUKRI_PASSWORD=your_password
   GEMINI_API_KEY=your_gemini_api_key
   KEYWORDS=Python Developer
   LOCATION=Hyderabad
   EXPERIENCE=2
   ```

### 4. Running the Agent

Start the automation:
```bash
python naukri_agent.py
```

## ⚠️ Important Notes

- **Manual Intervention**: Naukri may trigger OTP or Captcha during login. The script will wait for you to solve it manually in the browser window and then automatically detect when you've reached the dashboard.
- **Terms of Service**: Use this tool responsibly. Automating job applications may violate the platform's terms of service.
- **Selectors**: Web selectors change frequently. If the script fails to find a button, you may need to update the CSS selectors in `naukri_agent.py`.

## 📜 License

MIT License. See `LICENSE` for details (optional).
