# Datasheet Assistant

Ask questions about electronics datasheets in plain English, and get answers with page citations. Everything runs **100% locally** on your PC with [Ollama](https://ollama.com): no internet, no API keys, no data leaves your machine.

> **You:** What is the I2C address of the MAX30102?
> **Assistant:** The 7-bit I2C address is 0x57 (write 0xAE, read 0xAF) [max30102.pdf p.29]

## Features

- **Any number of datasheets.** Every PDF in the `datasheets/` folder is indexed automatically when the app starts.
- **Drag and drop.** Drop PDFs onto the app to add them instantly, with no restart.
- **Cited answers.** Every fact comes with its source file and page, e.g. `[lm7805.pdf p.3]`.
- **Desktop app.** It runs in its own window (pywebview) and launches from a desktop icon, with no console window.
- **Fully offline.** It uses local models through Ollama.
- **Smart indexing.** Only new PDFs are processed, and chunks of number-only "graph soup" are filtered out.

## How it works

This is a **RAG** (Retrieval-Augmented Generation) app. The model doesn't answer from memory. It answers from the passages of your datasheets that are most relevant to the question.

```
INDEXING (once per PDF)                         ANSWERING (every question)
PDF -> text per page (pymupdf)                  question -> vector (search_query: prefix)
    -> 200-word chunks, 40-word overlap             -> cosine similarity vs every chunk
    -> vectors (nomic-embed-text,                   -> top 8 chunks, labelled [file p.N]
       search_document: prefix)                     -> llama3.1 (temp 0, 8192 context)
    -> index.json                                   -> answer with citations
```

## Testing

```
Easy Questions:
(Q1) user: What is the I2C address of the MAX30102?
assistant: The I2C address of the MAX30102 is 0xAE (write address) and 0xAF (read address) [max30102.pdf p.29].

(Q2) user: What are the minimum, typical and maximum VDD supply voltages of the MAX30102?
assistant: I could not find the minimum, typical and maximum VDD supply voltages of the MAX30102 in the provided datasheet excerpts.

(Q3) user: How many samples can the MAX30102 FIFO store?
assistant: According to [max30102.pdf p.14], the FIFO can store up to 32 samples of data.
Also, according to [max30102.pdf p.14], the FIFO can store 192 total bytes of data, which is equivalent to 64 samples (since each sample is 3 bytes of data).
Therefore, the MAX30102 FIFO can store 32 samples of data.

(Q4) user: What is the part ID of the MAX30102, and which register holds it?
assistant: According to [max30102.pdf p.11], the part ID is stored in register 0xFE, and it is a 2-digit hexadecimal number (00 to FF) for part revision identification, denoted by *XX.

(Q5) user: Which mode setting puts the MAX30102 in SpO2 mode?
assistant: According to [max30102.pdf p.18], the SpO2 mode is set by the following mode setting:
011 SpO2 mode Red and IR
This is found in the Mode Control Table 5.                             
```

## Requirements

- Windows 10/11 (WebView2 is built in)
- [Python 3.13](https://www.python.org/downloads/)
- [Ollama](https://ollama.com/download), with these two models:
  ```
  ollama pull llama3.1
  ollama pull nomic-embed-text
  ```

## Installation

```
git clone https://github.com/EngineersCircuitBoard/Datasheet-Assistant
cd Datasheet-Assistant
py -3.13 -m pip install -r requirements.txt
```

> Use `py -3.13 -m pip` rather than plain `pip`. It installs into exactly the Python that runs the app.

## Usage

1. Make sure the Ollama app is running.
2. Put datasheet PDFs into the `datasheets/` folder (or drag them into the app later).
3. Start the app, using either of these:
   - `py -3.13 app.py`
   - the desktop shortcut (see below)
4. Ask questions in the chat. Naming the part ("LM7805 dropout voltage") gives the best results.

Inside the app:

- **Drop zone:** drag PDFs here (or click it to browse).
- **Rescan datasheets folder:** picks up PDFs you copied into the folder while the app was open.
- **Show library:** lists the indexed datasheets.
- **Close the window** to quit.

### Desktop shortcut (optional)

1. Find your Python folder by running `py -3.13 -c "import sys; print(sys.executable)"`.
2. Right-click the desktop and choose **New > Shortcut**, with this target:
   `"<python folder>\pythonw.exe" "<project folder>\app.py"`
3. In the shortcut's **Properties**, set **Start in** to the project folder, then use **Change Icon** to pick `datasheet.ico`.

`pythonw` runs without a console window. Any errors are written to `app_log.txt`.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | The app: Gradio layout (drop zone, buttons, chat) shown in a pywebview desktop window |
| `ingest.py` | Indexes PDFs: `add_pdf()` for one file, `sync_folder()` for the whole `datasheets/` folder. Run it directly to index without the app. |
| `chunk.py` | Reads PDFs page by page and splits them into overlapping chunks, skipping numeric graph data |
| `answer.py` | Retrieval and answering: cosine search, top-8 chunks, llama3.1 with citation rules. Run it directly for a terminal Q&A loop. |
| `datasheets/` | Your PDFs (not committed; see `.gitignore`) |
| `index.json` | Generated index of chunks and vectors (not committed) |
| `datasheet.ico` | App icon |
| `requirements.txt` | Python packages |

## Configuration

Settings are CAPITALISED constants at the top of each file:

| Setting | File | Default |
|---|---|---|
| `CHAT_MODEL` | `answer.py` | `llama3.1` |
| `EMBED_MODEL` | `ingest.py`, `answer.py` | `nomic-embed-text` |
| `TOP_K` | `answer.py` | `8` chunks per question |
| `num_ctx` | `answer.py` | `8192` tokens of context |
| chunk size / overlap | `chunk.py` | 200 / 40 words |

If you change the embedding model or chunk settings, delete `index.json` so everything gets re-indexed.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Install with `py -3.13 -m pip install -r requirements.txt` |
| App doesn't open from the shortcut | Check `app_log.txt`. Usually Ollama isn't running, or an old copy of the app is still open. |
| "no text found" for a PDF | It's a scanned (image) PDF. It needs OCR first. |
| Wrong or missing answers | Name the part in the question. Make sure the PDF is listed under **Show library**. |

## Built with

[Ollama](https://ollama.com) · [PyMuPDF](https://pymupdf.readthedocs.io) · [Gradio](https://gradio.app) · [pywebview](https://pywebview.flowrl.com)
