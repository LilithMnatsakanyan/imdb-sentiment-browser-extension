import joblib
from flask import Flask, request, jsonify
from flask_cors import CORS
import re
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk


try:
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
except LookupError:
    print("NLTK data not found. Downloading...")
    nltk.download('stopwords')
    nltk.download('wordnet')
except Exception as e:
    print(f"Այլ NLTK սխալ: {e}")

try:
    vectorizer_ngram = joblib.load('tfidf_vectorizer_ngram.joblib')
    model_ngram = joblib.load('logistic_regression_model_ngram.joblib')
    print("✅ Մոդելը և Vectorizer-ը հաջողությամբ բեռնվեցին։")
except FileNotFoundError:
    print("❌ Ֆայլերը չգտնվեցին։ Համոզվեք, որ 'tfidf_vectorizer_ngram.joblib' և 'logistic_regression_model_ngram.joblib' ֆայլերը գտնվում են այս թղթապանակում։")
    exit()

app = Flask(__name__)
CORS(app)

lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

def preprocess_text(text):
    """
    Մաքրում և լեմմատիզացիայի է ենթարկում տեքստը:
    """
    text = text.lower()
    # Հեռացնել HTML թեգերը, որոնք հաճախ հանդիպում են IMDB տվյալներում
    text = re.sub(r'<.*?>', '', text)
    # Հեռացնել URL-ները
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    # Հեռացնել `@` հիշատակումները
    text = re.sub(r'@\w+', '', text)
    # Թողնել միայն փոքրատառ լատինական տառերը և բացատները
    text = re.sub(r'[^a-z\s]', '', text)

    tokens = text.split()
    processed_tokens = [lemmatizer.lemmatize(word) for word in tokens if word not in stop_words]
    return " ".join(processed_tokens)

@app.route('/predict_sentiment', methods=['POST'])
def predict_sentiment():
    """
    API էնդփոյնթ՝ սենտիմենտի կանխատեսման համար։
    """
    # Ստուգում ենք մուտքային տվյալների առկայությունը
    if not request.json or 'text' not in request.json:
        return jsonify({'error': 'Missing "text" parameter in JSON body'}), 400

    raw_text = request.json['text']

    try:
        # 1. Նախապատրաստում (Preprocess)
        cleaned_review = preprocess_text(raw_text)

        # 2. Vectorization (Օգտագործելով պահպանված vectorizer-ը)
        review_tfidf = vectorizer_ngram.transform([cleaned_review])

        # 3. Կանխատեսում (Prediction)
        prediction = model_ngram.predict(review_tfidf)

        # 4. Արդյունքի վերադարձ
        sentiment = prediction[0]

        return jsonify({
            'sentiment': sentiment,
            'status': 'success',
            'model_used': 'Logistic Regression with N-grams (1, 2)'
        })
    except Exception as e:
        return jsonify({'error': f'Prediction failed: {e}'}), 500

if __name__ == '__main__':
    # Ծրագիրը կաշխատի http://127.0.0.1:5000 հասցեով
    print("\n💡 Flask API-ն գործարկվում է. http://127.0.0.1:5000/")
    app.run(debug=True, port=5000)