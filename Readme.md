# Sales Intelligence Automator 🚀

An AI-powered research agent designed to automate the lead discovery process. This tool takes company names or URLs, scrapes their official content, and uses a multi-step LangGraph workflow to fill in any information gaps via web search.

## 🏗️ System Architecture

The system is built using a **Directed Acyclic Graph (DAG)** pattern via **LangGraph**.

1. **Gather Phase**: Initially attempts to scrape the provided URL using BeautifulSoup.
2. **Analysis Phase**: GPT-4o parses the raw text into a structured Sales Brief.
3. **Validation**: A conditional edge checks if the brief has "Not Found" fields or low-quality data.
4. **Research Loop**: If data is insufficient, the LLM generates a surgical search query for Tavily API to find specific missing details, merging new findings with the original data.

## 🛠️ Tech Stack

- **Framework**: LangGraph & LangChain (State management and LLM orchestration).
- **LLM**: OpenAI GPT-4o (Chosen for superior structured output and reasoning).
- **Search**: Tavily AI (Optimized for LLM-ready search results).
- **Scraping**: BeautifulSoup4 & Requests (Lightweight and fast for initial site analysis).
- **UI**: Streamlit (For a functional, user-friendly interface).

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- OpenAI API Key
- Tavily API Key

### Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/your-username/sales-intelligence-automator.git](https://github.com/your-username/sales-intelligence-automator.git)
   cd sales-intelligence-automator
   ```

    

* **Install dependencies:**
  **Bash**

  ```
  pip install -r requirements.txt
  ```
* **Set environment variables:**
  Create a `.env` file in the root directory:
  **Code snippet**

  ```
  OPENAI_API_KEY=your_openai_key
  TAVILY_API_KEY=your_tavily_key
  ```
* **Run the App:**
  **Bash**

  ```
  streamlit run app.py
  ```
