# DisasterShield AI — simple guide for the website and presentation

Use this guide to understand what to click, what the results mean, and what to say in the presentation. Short definitions are intentional; the detailed method remains in the other project documents.

## What each website page does

| Page in the menu | What it does | In simple words |
|---|---|---|
| **Project guide** | Introduces the project and gives a short tour. | Start here if you feel unsure where to click. |
| **Rainfall overview** | Shows the date range, number of records, recent recorded value, and summary charts. | The project’s front page: what data we have and the main warning. |
| **Rainfall map** | Shows the requested study points for a chosen past date. | Where the selected rainfall estimates were requested. Not a flood map. |
| **Rainfall trends** | Shows daily and monthly patterns and summary statistics. | How rainfall changes over time. |
| **Check the data** | Counts blank values, repeated rows, missing dates, and identical place series. | A quality check so we know what to trust and what needs investigation. |
| **How did the models do?** | Compares the models and shows mistakes. | What the models catch and what they miss for unusually heavy rain. |
| **Try a what-if** | Changes recent-rain inputs for a past record and shows how the saved model score changes. | A learning experiment, not tomorrow’s weather or flood forecast. |
| **Data and methods** | Explains the source, target, split, scores, and limitations. | The evidence behind the project. |
| **Community data needed** | Lists the information required for a defensible community comparison. | What is missing before we can make a real community ranking. |
| **Try a community score** | Accepts your cited scores and combines them with selected weights. | A transparent calculator; it does not supply or verify the input scores. |
| **Add flood records** | Accepts a sourced event CSV, summarizes it, and maps its rows. | Explore documented reports you provide; no event inventory is bundled. |
| **Create a report** | Downloads a selected rainfall summary and the rows behind it. | Make a small report you can review or share. |

## What the main controls mean

- **Which rainfall point?** filters to one requested location. “All study points” includes every requested point.
- **Which dates?** limits the rainfall rows and charts to a date range.
- **Download** saves the rows or summary shown on that page to your computer.
- **Run the past-data comparison** applies a change to the stored rainfall features for one old date and reruns the saved model.
- **Model score** is the model’s ranking output for heavy rainfall. It is not a reliable real-world probability.
- **Weights** say how strongly each supplied part contributes to the community index. Changing weights may change the order.
- **Source columns** record where each uploaded community value came from. A citation does not by itself prove the value is correct.

## Important words in plain language

- **Rainfall estimate:** a daily amount derived from a gridded NASA data product. It is not a reading from a rain gauge in every district.
- **Extreme-rain target:** in this first model, “yes” means the next day’s rainfall is above 17.19 mm/day. That threshold was calculated from training-period rainfall.
- **Training data:** earlier dates the model learned patterns from.
- **Test data:** later dates kept aside to see how the fitted model behaves on data it did not train on.
- **Precision:** among the days the model marked as extreme rain, how many really crossed the target threshold? Low precision means many false alarms for this target.
- **Recall:** among all days that crossed the target threshold, how many did the model catch? Low recall means many missed heavy-rain days.
- **Community priority index:** a weighted comparison of supplied numbers. It is not a flood probability or an official ranking.

## Slide-by-slide: what to show and what to say

### Slide 1 — The project question

**Put on the slide:** project title, Chennai study area, and the question: “Can recent rainfall help identify unusually heavy rainfall on the following day?”

**What it means:** we are starting with a question the available data can answer. The available data do not yet tell us where flooding occurred.

**Say:** “I built a rainfall research prototype for Chennai and nearby requested points. The first model studies next-day heavy rainfall, because we do not yet have verified flood labels for a true flood-prediction model.”

### Slide 2 — What data we have

**Put on the slide:** NASA POWER daily precipitation estimates, four requested locations, dates 2001–2026, and the spatial-repeat warning.

**What it means:** there are 37,852 rows, but the source is gridded rainfall. Chennai, Kancheepuram, and Tiruvallur currently have identical time series, so we must not present them as three independent rainfall records.

**Say:** “These are point requests from a gridded source, not four local weather stations. The data check found three identical series, which limits comparisons between those locations.”

### Slide 3 — How the model was prepared

**Put on the slide:** past rainfall features, the 17.19 mm/day threshold, and the chronological train / reserved validation / final test split.

**What it means:** the model uses rainfall from previous days and the month of the year to classify whether the following day crosses the threshold. Later dates were kept for the final check so the evaluation follows time order.

**Say:** “I used recent rainfall totals and seasonal information. I set the extreme-rain threshold using training dates only, then checked the final model on later dates.”

### Slide 4 — What the model results say

**Put on the slide:** 5,672 test rows, 259 extreme-rain rows, and a small comparison table:

| Model | Precision | Recall | Average precision |
|---|---:|---:|---:|
| Logistic regression | 0.111 | 0.799 | 0.163 |
| Random forest | 0.264 | 0.124 | 0.165 |

**What it means:** logistic regression catches many extreme-rain target days but also flags many days that do not cross the target threshold. The random forest has fewer false alarms among its flags but misses many target days. Neither result is an evaluation of flood warnings.

**Say:** “There is a trade-off. Logistic regression catches more of the heavy-rain days, while the random forest misses many. Because these days are uncommon, I show precision and recall instead of relying on accuracy alone.”

### Slide 5 — The website

**Put on the slide:** a screenshot of the Project guide or Rainfall overview, plus a short list: explore rainfall, check the data, inspect model results, try a past-data scenario, export a report.

**What it means:** the website lets a reviewer inspect the source data, see checks and model errors, and download the records behind a summary. It does not issue warnings.

**Say:** “The dashboard is an interface for examining the evidence. I’ll show the rainfall overview, data checks, model trade-offs, and a report download.”

### Slide 6 — What must happen next

**Put on the slide:** verified flood-event labels, local boundaries, exposure and vulnerability data, spatial testing, and stakeholder review.

**What it means:** these are research requirements before changing the claim from heavy-rain analysis to actual community flood-risk prioritization.

**Say:** “The most important next step is collecting reliable flood-event data and resolving spatial coverage. Then the model can be evaluated against observed flooding, and any community index can use cited local information.”

## A short answer if faculty asks “Does it predict floods?”

“Not in this version. It identifies a rainfall threshold case for the next day. Verified flood labels, inundation data, and local exposure and vulnerability data are not included, so I describe this as an exploratory rainfall prototype.”
