import time
import os
import json
import config
import gemini_utils
from playwright.sync_api import sync_playwright

PROCESSED_JOBS_FILE = "processed_jobs.json"

class NaukriAgent:
    def __init__(self):
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.launch(headless=False)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        self.processed_jobs = self.load_processed_jobs()

    def load_processed_jobs(self):
        if os.path.exists(PROCESSED_JOBS_FILE):
            try:
                with open(PROCESSED_JOBS_FILE, "r") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_processed_job(self, job_id):
        if job_id not in self.processed_jobs:
            self.processed_jobs.append(job_id)
            with open(PROCESSED_JOBS_FILE, "w") as f:
                json.dump(self.processed_jobs, f)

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
                # Extract Job ID to avoid duplicates
                job_id = job.get_attribute("data-job-id")
                if not job_id:
                    # Fallback to title/link combination as a unique key if data-job-id is missing
                    title_elem = job.query_selector(".title")
                    job_id = title_elem.get_attribute("href") if title_elem else None
                
                if job_id and job_id in self.processed_jobs:
                    print(f"Skipping job {job_id} - already processed.")
                    continue

                # Check if it's an external application
                job_text = job.inner_text().lower()
                if "apply on company site" in job_text or "external" in job_text:
                    print("Skipping external application job.")
                    if job_id: self.save_processed_job(job_id)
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
                    if job_id: self.save_processed_job(job_id)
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
                    try:
                        description = job_page.inner_text("main", timeout=5000)
                    except:
                        description = "Could not extract description."

                analysis = gemini_utils.analyze_job(description[:2000])
                print(f"Gemini Analysis: {analysis}")

                if "Suitability: Yes" in analysis:
                    print("Job is suitable.")
                    if target_apply_btn:
                        print(f"Internal Apply button found: {target_apply_btn.inner_text()}")
                        print("Applying now...")
                        target_apply_btn.click()
                        time.sleep(5) # Wait for potential questionnaire
                        self.handle_questionnaire(job_page, description)
                        print("Application process finished for this job.")
                    else:
                        print("Direct apply button not found specifically but page seems internal.")
                if job_id: self.save_processed_job(job_id)
                
                try:
                    job_page.close()
                except:
                    pass
                time.sleep(1)

            except Exception as e:
                print(f"Error processing job: {e}")
                try:
                    if 'job_page' in locals(): job_page.close()
                except: pass

    def handle_questionnaire(self, job_page, job_description):
        try:
            # Look for common input fields or form indicators
            inputs = job_page.query_selector_all("input[type='text'], input[type='number'], textarea")
            if len(inputs) == 0:
                return # No text questionnaire found

            print("Questionnaire detected! Asking Gemini for answers...")
            
            # Extract page text to send to Gemini
            page_text = job_page.inner_text("body")
            user_context = f"Experience: {config.EXPERIENCE} years, Skills: {config.KEYWORDS}, Location: {config.LOCATION}"
            
            # Get answers as JSON
            answers_raw = gemini_utils.get_form_answers(page_text, user_context)
            try:
                answers = json.loads(answers_raw)
            except:
                print(f"Failed to parse Gemini answers: {answers_raw}")
                return

            print(f"Gemini suggests: {answers}")

            # Attempt to fill the fields
            for label, value in answers.items():
                try:
                    # Try to find field by label (fuzzy match)
                    # Playwright's get_by_label is very effective here
                    field = job_page.get_by_label(label, exact=False)
                    if field.count() > 0:
                        print(f"Filling '{label}' with '{value}'")
                        field.first.fill(str(value))
                        continue
                    
                    # Alternative: search by placeholder or text
                    field = job_page.get_by_placeholder(label, exact=False)
                    if field.count() > 0:
                        field.first.fill(str(value))
                        continue
                        
                except Exception as fe:
                    print(f"Could not fill field '{label}': {fe}")

            # After filling, look for a "Submit" or "Save" or "Apply" button inside the questionnaire
            submit_btn = job_page.query_selector("button:has-text('Submit'), button:has-text('Save'), button:has-text('Apply')")
            if submit_btn:
                print("Clicking Submit on questionnaire...")
                submit_btn.click()
                time.sleep(3)
            
        except Exception as e:
            print(f"Error handling questionnaire: {e}")

    def search_and_apply(self, keywords, location, max_pages=5):
        # Initial search
        print(f"Searching for {keywords} in {location}")
        search_url = f"https://www.naukri.com/{keywords.replace(' ', '-')}-jobs-in-{location.replace(' ', '-')}"
        self.page.goto(search_url)
        time.sleep(5)

        for page_num in range(1, max_pages + 1):
            print(f"\n--- Processing Page {page_num} ---")
            
            # Wait for job cards to load
            try:
                self.page.wait_for_selector(".srp-jobtuple-wrapper", timeout=10000)
            except:
                print("No job cards found on this page. Ending search.")
                break

            # Check if there are results
            if self.page.query_selector(".no-result") or "Found 0 jobs" in self.page.content():
                print("No jobs found for this search.")
                break
                
            self.apply_to_jobs()
            
            if page_num < max_pages:
                # Try to find and click the Next button
                # The 'Next' button on Naukri often has specific class names or text
                next_btn = self.page.query_selector("a.styles_btn-secondary__2AsIP:has-text('Next')")
                if not next_btn:
                    # Fallback selectors
                    next_btn = self.page.get_by_text("Next", exact=True)
                
                if next_btn and next_btn.is_visible():
                    print("Moving to next page...")
                    next_btn.click()
                    time.sleep(5) # Wait for page to refresh
                else:
                    print("No 'Next' button found or it's not clickable. Ending search.")
                    break

    def close(self):
        self.browser.close()
        self.pw.stop()

if __name__ == "__main__":
    if not config.GEMINI_API_KEY or config.GEMINI_API_KEY == "your_gemini_api_key":
        print("Please set your GEMINI_API_KEY in .env file.")
    else:
        agent = NaukriAgent()
        if agent.login():
            # Now searching and applying with reliable pagination
            agent.search_and_apply(config.KEYWORDS, config.LOCATION, max_pages=5)
            print("\nApplication run complete.")
        agent.close()
