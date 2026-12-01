# Research

Early work (Sprint 2) on one question: **how do you rate a road's condition from an overhead photo?**

Before the team had a CNN, we tested whether road damage (cracks, potholes, patches) can be measured in NJGIN aerial
images at all, and defined the 1–5 scale the app still uses. None of this code runs in the app. The app rates roads
with the CNN in `backend/CNN/` (model in `app/`).

## Files (`road-classification/`)

| File | What it is |
|---|---|
| `ROAD_RATING_RUBRIC.md` | The rating scheme: what each level from 5 (excellent) to 1 (do not travel) looks like from above, what can and can't be seen in aerial images, and how to label images for training. |
| `navi_gator_road_classification.ipynb` | Notebook showing the idea step by step on three synthetic road images: measure the damage, score it 1–5, and check the scores match what you see. |
| `road_condition_features.py` | The notebook's method as a command-line tool for real images. Point it at a folder of road images; it measures cracking, roughness, potholes and patches, scores each image 1–5, and saves a picture of what it found. |
| `street_evaluator.py` | Rates one street from its segment screenshots (the auto-clicker's numbered images, e.g. `CC_14H_Chews_Landing_Road_###.png`). Scores each segment 1–5 and gives the street an average and a worst segment. |
| `road_labels_template.csv` | Blank sheet for hand-labeling road images 1–5 (file name, location, sector, level, who labeled it, notes). Has two example rows. |

## How it led to the CNN

1. **Rubric:** defined the 1–5 scale (based on PASER, a standard pavement scale).
2. **Notebook and scripts:** showed the damage is measurable, so a model could learn it.
3. **CNN:** the team labeled real road images and trained a CNN on them (`backend/CNN/`), which replaced the
   hand-tuned scoring here.

The rubric also describes turning ratings into routing costs so routes avoid bad roads. That wasn't built: the app
rates each candidate route and recommends one instead.

## Running the scripts

Needs Python 3 with these packages:

```bash
pip install numpy scikit-image matplotlib scipy pillow
```

```bash
python road_condition_features.py my_road_images/ --out analysis
python street_evaluator.py my_street_screenshots/ --street "Chews_Landing_Road"
```

`road_condition_features.py` prints a table and a worst-to-best ranking, and saves one picture per image in
`analysis/`. `street_evaluator.py` prints a score per segment and saves `street_results/street_rating.png`.
The score cutoffs are rough guesses tuned on a few roads, so treat the results as a demo, not a measurement.
