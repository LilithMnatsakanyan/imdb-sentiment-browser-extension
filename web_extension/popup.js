// Լսում է կոճակի սեղմումը
document.addEventListener('DOMContentLoaded', () => {
    const analyzeBtn = document.getElementById('analyzeBtn');
    analyzeBtn.addEventListener('click', () => {
        // 1. Ստանում է ակտիվ էջի ID-ն
        chrome.tabs.query({active: true, currentWindow: true}, (tabs) => {
            if (tabs.length === 0) return;

            // 2. Ներարկում է getSelectedText ֆունկցիան՝ նշված տեքստը ստանալու համար
            chrome.scripting.executeScript({
                target: {tabId: tabs[0].id},
                function: getSelectedText,
            }, (results) => {
                if (results && results[0] && results[0].result) {
                    analyzeSentiment(results[0].result);
                } else {
                    displayResult('No text selected.', 'neutral');
                }
            });
        });
    });
});

// Ֆունկցիա, որը կատարվում է բաց էջի համատեքստում՝ նշված տեքստը վերադարձնելու համար
function getSelectedText() {
    return window.getSelection().toString();
}

// Ցուցադրում է արդյունքը popup.html-ում
function displayResult(message, sentimentClass) {
    const resultDiv = document.getElementById('result');
    resultDiv.textContent = message;
    resultDiv.className = sentimentClass;
}

// 4. Ուղարկում է տեքստը Flask API-ին
function analyzeSentiment(text) {
    displayResult('Analyzing...', 'neutral');

    // Ձեր Flask API-ի հասցեն
    const API_URL = 'http://127.0.0.1:5000/predict_sentiment';

    fetch(API_URL, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text: text })
    })
        .then(response => {
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            if (data.sentiment) {
                const sentiment = data.sentiment;
                const sentimentText = sentiment.charAt(0).toUpperCase() + sentiment.slice(1);
                displayResult(sentimentText, sentiment);
            } else {
                displayResult(`API Error: ${data.error || 'Unknown error'}`, 'negative');
            }
        })
        .catch(error => {
            console.error('Fetch error:', error);
            displayResult('Connection Error (Is the Flask API running?)', 'negative');
        });
}