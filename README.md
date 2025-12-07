# Meeting Task Extractor 🤖📝

This tool automatically reads your meeting transcripts (from Granola), finds the tasks using AI, and saves them to your Google Sheet.

## 🚀 Setup Guide (One-time only)

You are not a coder? No problem! Follow these steps carefully.

### Step 1: Get the Code Ready
1.  Open your **Terminal** app.
2.  Run this command to install the necessary tools (copy and paste):
    ```bash
    pip install -r requirements.txt
    ```

### Step 2: Get a Google Gemini API Key 💎
1.  Go to [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey).
2.  Click **"Create API key"**.
3.  Choose or create a Google Cloud project.
4.  **Copy the key** (it starts with `AIza...`).
5.  Open the file `secrets/.env` in this folder (create it if it doesn't exist, using `.env.example` as a template).
6.  Paste your key like this: `GEMINI_API_KEY=AIzaSy...`.

### Step 3: Get Google Sheets Access 📊
1.  Go to the [Google Cloud Console](https://console.cloud.google.com/).
2.  Create a **New Project** (call it "Task Extractor").
3.  Search for **"Google Sheets API"** in the search bar and click **Enable**.
4.  Go to **Credentials** (on the left sidebar) -> **Create Credentials** -> **Service Account**.
5.  Name it "sheet-updater". Click **Done**.
6.  Click on the new email address specifically created (e.g., `sheet-updater@...`).
7.  Go to the **Keys** tab -> **Add Key** -> **Create new key** -> **JSON**.
8.  A file will download. **Rename it to `keys.json`** and move it into the `secrets/` folder of this project.

### Step 4: Prepare your Google Sheet
1.  Create a new Google Sheet.
2.  Add these headers in the first row:
    *   Sr No
    *   Task Category
    *   Task Description
    *   Discussion Date
    *   Expected Completion Date
    *   Task Owner Name
    *   Other Relevant Remarks
3.  **Share the Sheet**: Click the "Share" button and invite the "Service Account Email" you saw in Step 3 (it looks like an email address). Give it **Editor** access.
4.  **Get the ID**: Look at the URL of your sheet. It looks like this:
    `docs.google.com/spreadsheets/d/`**`1A2B3C4D5E6F7G8H9I0J`**`/edit`
    Copy that long string of random characters.
5.  Paste it into your `secrets/.env` file where it says `SPREADSHEET_ID=...`.

---

## 🏃‍♂️ How to Run It

1.  **Export**: Copy your meeting transcript from Granola.
2.  **Paste**: Create a new text file in the `transcripts/` folder (e.g., `monday_sync.txt`) and paste the text there.
3.  **Run**:
    In your Terminal, run:
    ```bash
    python main.py
    ```
4.  **Done!**: Check your Google Sheet. The tasks should be there! 🎉
