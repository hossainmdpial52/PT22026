import os

os.environ["NO_PROXY"] = "127.0.0.1,localhost"
os.environ["no_proxy"] = "127.0.0.1,localhost"

import re
from collections import Counter
import gradio as gr


# Common shobdo, ja keyword hishebe dorkar nai
STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "of", "to", "in", "on", "at",
    "for", "with", "by", "from", "as", "is", "are", "was", "were", "be", "been",
    "it", "its", "this", "that", "these", "those", "i", "you", "he", "she",
    "we", "they", "them", "his", "her", "our", "your", "their", "not", "no",
    "so", "than", "then", "too", "very", "can", "will", "just", "do", "does",
    "did", "has", "have", "had", "about", "into", "over", "also", "which",
    "who", "what", "when", "where", "how", "all",
}


# ---------- Feature 1: Text Summarizer ----------
def summarize_text(text, num_sentences):
    if not text.strip():
        return "Please enter some text."

    # lekha ke sentence e bhenge nei
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [s for s in sentences if s.strip()]
    num_sentences = int(num_sentences)

    # sentence kom thakle puro lekhai ferot dei
    if len(sentences) <= num_sentences:
        return text.strip()

    # kon shobdo koybar ashechhe gone (common shobdo bad diye)
    all_words = re.findall(r"[A-Za-z0-9']+", text.lower())
    word_counts = Counter(w for w in all_words if w not in STOPWORDS)

    # prottek sentence ke score dei: important shobdo joto beshi, score toto beshi
    scores = []
    for index, sentence in enumerate(sentences):
        words = re.findall(r"[A-Za-z0-9']+", sentence.lower())
        words = [w for w in words if w not in STOPWORDS]
        if words:
            score = sum(word_counts[w] for w in words) / len(words)
        else:
            score = 0
        scores.append((score, index))

    # sobcheye beshi score er sentence gulo nei
    best = sorted(scores, reverse=True)[:num_sentences]

    # mul lekhar order e shajai
    best_indexes = sorted(index for score, index in best)

    summary = " ".join(sentences[i] for i in best_indexes)
    return summary


# ---------- Feature 2: Word Counter ----------
def count_words(text):
    words = text.split()
    word_count = len(words)
    chars_with_spaces = len(text)
    chars_without_spaces = len(text.replace(" ", ""))

    result = (
        f"Words: {word_count}\n"
        f"Characters (with spaces): {chars_with_spaces}\n"
        f"Characters (without spaces): {chars_without_spaces}"
    )
    return result


# ---------- Feature 3: Keyword Extractor ----------
def extract_keywords(text, top_n):
    if not text.strip():
        return "Please enter some text."

    all_words = re.findall(r"[A-Za-z0-9']+", text.lower())
    keywords = [w for w in all_words if w not in STOPWORDS and len(w) > 2]

    if not keywords:
        return "No keywords found."

    most_common = Counter(keywords).most_common(int(top_n))

    lines = []
    for number, (word, count) in enumerate(most_common, 1):
        lines.append(f"{number}. {word} ({count})")

    return "\n".join(lines)


# ---------- Feature 4: Text Analyzer ----------
def analyze_text(text):
    words = text.split()
    word_count = len(words)

    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    sentence_count = len(sentences)

    paragraphs = [p for p in text.split("\n\n") if p.strip()]
    paragraph_count = len(paragraphs)

    if sentence_count > 0:
        average = word_count / sentence_count
    else:
        average = 0

    result = (
        f"Sentences: {sentence_count}\n"
        f"Paragraphs: {paragraph_count}\n"
        f"Words: {word_count}\n"
        f"Average words per sentence: {average:.1f}"
    )
    return result


# ---------- Feature 5: Text Cleaner ----------
def clean_text(text):
    lines = text.splitlines()
    cleaned_lines = []
    last_was_blank = False

    for line in lines:
        line = re.sub(r"[ \t]+", " ", line).strip()

        if line:
            cleaned_lines.append(line)
            last_was_blank = False
        else:
            if not last_was_blank and cleaned_lines:
                cleaned_lines.append("")
                last_was_blank = True

    return "\n".join(cleaned_lines).strip()


# ---------- App layout ----------
with gr.Blocks(title="Smart Text Assistant") as demo:
    gr.Markdown("# Smart Text Assistant")

    with gr.Tab("Text Summarizer"):
        input1 = gr.Textbox(lines=8, label="Your text")
        slider1 = gr.Slider(1, 10, value=3, step=1, label="Number of sentences")
        output1 = gr.Textbox(lines=6, label="Summary")
        button1 = gr.Button("Summarize")
        button1.click(summarize_text, [input1, slider1], output1)

    with gr.Tab("Word Counter"):
        input2 = gr.Textbox(lines=8, label="Your text")
        output2 = gr.Textbox(lines=4, label="Result")
        button2 = gr.Button("Count")
        button2.click(count_words, input2, output2)

    with gr.Tab("Keyword Extractor"):
        input3 = gr.Textbox(lines=8, label="Your text")
        slider3 = gr.Slider(1, 20, value=5, step=1, label="Number of keywords")
        output3 = gr.Textbox(lines=6, label="Keywords (with count)")
        button3 = gr.Button("Extract")
        button3.click(extract_keywords, [input3, slider3], output3)

    with gr.Tab("Text Analyzer"):
        input4 = gr.Textbox(lines=8, label="Your text")
        output4 = gr.Textbox(lines=5, label="Analysis")
        button4 = gr.Button("Analyze")
        button4.click(analyze_text, input4, output4)

    with gr.Tab("Text Cleaner"):
        input5 = gr.Textbox(lines=8, label="Your text")
        output5 = gr.Textbox(lines=8, label="Cleaned text")
        button5 = gr.Button("Clean")
        button5.click(clean_text, input5, output5)


if __name__ == "__main__":
    demo.launch()