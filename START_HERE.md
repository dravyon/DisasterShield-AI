# Start here

## 1. Extract and open

Extract the ZIP to a folder you can find again. In VS Code, use File → Open Folder and select the extracted DisasterShield_AI_Capstone folder.

## 2. Install the website packages

Open Terminal → New Terminal in VS Code. Run the following from the extracted project root:

    python --version
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

PowerShell may block environment activation scripts on some computers. These commands call the project environment directly, so activation is not needed.

## 3. Launch the website

    .\.venv\Scripts\python.exe -m streamlit run app.py

Open the local link printed by Streamlit. Keep the terminal running while using the site. Press Ctrl+C there when you want to stop it.

## 4. Explore the pages

Start at **Project guide** if this is your first time using the website. It explains the pages and the main terms in simple words. The full plain-language walkthrough is in `docs/plain_language_guide.md`.

- **Rainfall overview:** see the study coverage and key warning.
- **Rainfall map** and **Rainfall trends:** explore where and when the rainfall estimates were requested.
- **Check the data:** find missing dates, bad values, and repeated location records.
- **How did the models do?** and **Try a what-if:** understand what the model catches and explore a change using a past date.
- **Data and methods:** read where the data came from and what the model can claim.
- **Community data needed** and **Try a community score:** see required evidence, or calculate an index from your own sourced scores.
- **Add flood records:** upload sourced rows for a session-only summary and map. A blank template is in docs/flood_event_inventory_template.csv.
- **Create a report:** download a rainfall summary and its selected data rows.

The map background uses OpenStreetMap tiles and needs an internet connection. The rainfall data and analysis files are bundled locally.

## 5. Continue the capstone

1. Finish the source audit in docs/data_sources.md.
2. Resolve the repeated rainfall series and choose a spatial dataset appropriate to the planned map scale.
3. Find dated and geographically useful flood labels or formally retain extreme rainfall as the model target.
4. Rebuild the dataset and evaluation plan before model tuning.
5. Add verified boundary, exposure, and vulnerability inputs before calculating community priorities.
6. Update the pages and documentation using only actual sourced data and measured results.

The included baseline result is exploratory. It does not validate a flood warning or identify street-level risk. Priority scoring only runs on values supplied with citations; the app does not include validated community indicators.
