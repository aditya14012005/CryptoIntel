
import pandas as pd
import re
import html
from pathlib import Path


RAW_FILE = "data/raw/crypto_news.csv"
PROCESSED_FILE = "data/processed/cleaned_news.csv"


def clean_text(text):
    """Clean HTML tags, entities and extra whitespace."""

    if pd.isna(text):
        return ""

    text = str(text)

    # Decode HTML entities
    text = html.unescape(text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Normalize multiple spaces and newlines
    text = re.sub(r"\s+", " ", text)

    # Remove leading and trailing spaces
    text = text.strip()

    return text


def preprocess_news():

    print("Loading raw news dataset...")

    df = pd.read_csv(RAW_FILE)

    print("Original dataset:", df.shape)

    # Handle missing values in text columns
    df["title"] = df["title"].fillna("")
    df["description"] = df["description"].fillna("")

    # Clean text columns
    df["title"] = df["title"].apply(clean_text)
    df["description"] = df["description"].apply(clean_text)

    # Normalize URL and source fields
    df["url"] = df["url"].fillna("").astype(str).str.strip()
    df["source"] = df["source"].fillna("").astype(str).str.strip()

    # Remove records without title or URL
    df = df[
        (df["title"] != "") &
        (df["url"] != "")
    ]

    # Remove duplicate URLs
    df = df.drop_duplicates(subset=["url"])

    # Create processed directory if it does not exist
    Path("data/processed").mkdir(
        parents=True,
        exist_ok=True
    )

    # Save cleaned dataset
    df.to_csv(
        PROCESSED_FILE,
        index=False,
        encoding="utf-8"
    )

    print("\nData preprocessing completed!")
    print("Cleaned dataset:", df.shape)
    print("Saved to:", PROCESSED_FILE)


if __name__ == "__main__":
    preprocess_news()
