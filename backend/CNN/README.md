# CNN

`road_cnn_training_2.ipynb` trains the road-condition CNN (road photo → 1–5 rating).

The trained model (`road_cnn.keras`) and the code that loads it (`road_classifier.py`) live in `app/`, where the
app uses them. To retrain, run the notebook and copy the new `road_cnn.keras` into `app/`.

The notebook reads R2 keys from the `CLOUDFLARE_R2_ACCESS_KEY_ID` and `CLOUDFLARE_R2_SECRET_ACCESS_KEY`
environment variables. Never paste keys into the notebook.
