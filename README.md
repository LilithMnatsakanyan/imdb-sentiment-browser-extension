# IMDB sentiment browser extension

My NLP course project: a sentiment classifier for movie reviews, served by a small Flask API and used from a Chrome extension. Select a review on any web page, click the extension, and it says whether the review is positive or negative.

Course project for the Natural Language Processing course at the National Polytechnic University of Armenia (2025), supervised by [Karen Nikoghosyan](https://github.com/karennik98).

## How it works

```mermaid
flowchart LR
    A[Text selected on a web page] --> B[Chrome extension popup]
    B -- POST /predict_sentiment --> C[Flask API]
    C --> D[Clean and lemmatize]
    D --> E[TF-IDF unigrams + bigrams]
    E --> F[Logistic regression]
    F -- positive / negative --> B
```

1. **Data.** `IMDB Dataset.csv`: 50,000 movie reviews, 25,000 positive and 25,000 negative. Split 80/20 into 40,000 training and 10,000 test reviews, stratified by label.
2. **Preprocessing** with NLTK. Lowercase the text, then remove HTML tags, URLs, `@` mentions and non-letter characters. Drop English stopwords and lemmatize with WordNet.
3. **Models.** Logistic regression on TF-IDF features (20,000 features). I compared two models: one on unigrams and one on unigrams and bigrams.
4. **Serving.** The notebook saves the vectorizer and the model with `joblib`. `api_server.py` loads them and exposes `POST /predict_sentiment` on `http://127.0.0.1:5000`.
5. **Extension.** A Manifest V3 Chrome extension (`web_extension/`). It reads the selected text from the active tab, sends it to the API and shows the result in the popup.

## Results

On the 10,000 test reviews:

| Model | TF-IDF n-grams | Accuracy |
|---|---|---|
| Logistic regression | (1, 1) | 0.8940 |
| Logistic regression | (1, 2) | **0.8965** |

The bigram model is the one the API serves. Per-class results:

| Class | Precision | Recall | F1 |
|---|---|---|---|
| negative | 0.91 | 0.88 | 0.90 |
| positive | 0.89 | 0.91 | 0.90 |

Confusion matrix of the first (unigram) model on the test set:

![Confusion matrix: 4,416 and 4,524 correct, 584 and 476 errors](assets/confusion_matrix_unigram_model.png)

## Run it

```bash
pip install pandas scikit-learn nltk tqdm matplotlib seaborn joblib flask flask-cors
```

1. Put `IMDB Dataset.csv` (not included) next to `sentiment_analysis.ipynb` and run the notebook. It writes `tfidf_vectorizer_ngram.joblib` and `logistic_regression_model_ngram.joblib`.
2. Start the API from the folder that holds those two files: `python api_server.py`
3. In Chrome open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and pick the `web_extension` folder.
4. Select the text of a review on any page, open the extension and click the button.

## Files

| Path | What it is |
|---|---|
| `sentiment_analysis.ipynb` | Data exploration, preprocessing, training, evaluation, saving the model |
| `api_server.py` | Flask API around the saved model |
| `web_extension/` | Chrome extension: `manifest.json`, `popup.html`, `popup.js` |

Code comments and log messages are in Armenian.

## Limitations

- The API runs only on your own machine; the extension expects it at `127.0.0.1:5000`.
- The trained model files and the dataset are not in the repository, so the notebook has to be run first.
- It is a bag-of-words model: it sees word order only within bigrams.
