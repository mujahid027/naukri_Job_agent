import time
import config
import gemini_utils
from playwright.sync_api import sync_playwright

class NaukriAgent:
    def __init__(self):
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(headless=False)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

    def login(self):
        print(f"Attempting to login for: {config.EMAIL}")
        self.page.goto("https://www.naukri.com/nlogin/login")
        
        # Check if already logged in (cookies might be saved in context)
        if "mnjuser" in self.page.url:
            print("Already logged in!")
            return True

        self.page.fill("#usernameField", config.EMAIL)
        self.page.fill("#passwordField", config.PASSWORD)
        self.page.click("button[type='submit']")
        
        print("Waiting for login to complete... Please solve any OTP or Captcha in the browser.")
        
        # Wait for either the dashboard URL or a specific logged-in element
        try:
            # Wait for up to 60 seconds for the dashboard
            self.page.wait_for_url("**/mnjuser/homepage**", timeout=60000)
            print("Login successful!")
            return True
        except Exception:
            # Fallback check for elements if URL redirection is different
            if self.page.query_selector(".nI-gNb-drawer") or "mnjuser" in self.page.url:
                print("Login successful (detected via element/URL)!")
                return True
            
            print(f"Direct detection failed. Current URL: {self.page.url}")
            print("If you have successfully logged in, please press enter to continue...")
            input() # Wait for user signal
            return True

    def search_jobs(self, keywords, location):
        print(f"Searching for {keywords} in {location}")
        # Simplest way is to use URL parameters if possible, or navigate to search page
        search_url = f"https://www.naukri.com/{keywords.replace(' ', '-')}-jobs-in-{location.replace(' ', '-')}"
        self.page.goto(search_url)
        time.sleep(3)

    def apply_to_jobs(self):
        # Find all job cards
        jobs = self.page.query_selector_all(".srp-jobtuple-wrapper")
        print(f"Found {len(jobs)} jobs on this page.")

        for job in jobs:
            try:
                # Check if it's an external application
                job_text = job.inner_text().lower()
                if "apply on company site" in job_text or "external" in job_text:
                    print("Skipping external application job.")
                    continue

                title_elem = job.query_selector(".title")
                title = title_elem.inner_text() if title_elem else "Unknown"
                print(f"\nProcessing Job: {title}")

                # Click search result to open job details
                with self.context.expect_page() as new_page_info:
                    title_elem.click()
                job_page = new_page_info.value
                
                # Wait for page to load with a reasonable timeout
                try:
                    job_page.wait_for_load_state("networkidle", timeout=10000)
                except:
                    pass

                # Verify if the Apply button on the new page is internal
                # Internal buttons usually say 'Apply' or 'Register and Apply' (if not logged in properly)
                # External buttons usually say 'Apply on company site'
                apply_buttons = job_page.query_selector_all("button")
                is_internal = False
                target_apply_btn = None

                for btn in apply_buttons:
                    btn_text = btn.inner_text().lower()
                    if "apply" in btn_text and "company site" not in btn_text:
                        is_internal = True
                        target_apply_btn = btn
                        break
                
                if not is_internal:
                    print("Job application is external or 'Apply on company site'. Skipping...")
                    job_page.close()
                    continue

                # Get job description - try multiple common selectors
                description = ""
                for selector in [".job-desc", ".jd-container", ".job-description-content", "section.job-desc"]:
                    try:
                        elem = job_page.query_selector(selector)
                        if elem:
                            description = elem.inner_text(timeout=5000)
                            if description: break
                    except:
                        continue
                
                if not description:
                    # Fallback: get text from the main container
                    try:
                        description = job_page.inner_text("main", timeout=5000)
                    except:
                        description = "Could not extract description."

                analysis = gemini_utils.analyze_job(description[:2000]) # Limit characters for Gemini
                print(f"Gemini Analysis: {analysis}")

                if "Suitability: Yes" in analysis:
                    print("Job is suitable.")
                    if target_apply_btn:
                        print(f"Internal Apply button found: {target_apply_btn.inner_text()}")
                        print("Applying now...")
                        target_apply_btn.click()
                        time.sleep(5) # Wait for questionnaire/confirmation
                        print("Application submitted (or redirected to questionnaire).")
                    else:
                        print("Direct apply button not found specifically but page seems internal.")
                
                job_page.close()
                time.sleep(1)

            except Exception as e:
                print(f"Error processing job: {e}")
                try:
                    if 'job_page' in locals(): job_page.close()
                except: pass

    def close(self):
        self.browser.close()
        self.pw.stop()

if __name__ == "__main__":
    if not config.GEMINI_API_KEY or config.GEMINI_API_KEY == "your_gemini_api_key":
        print("Please set your GEMINI_API_KEY in .env file.")
    else:
        agent = NaukriAgent()
        if agent.login():
            agent.search_jobs(config.KEYWORDS, config.LOCATION)
            agent.apply_to_jobs()
        agent.close()
