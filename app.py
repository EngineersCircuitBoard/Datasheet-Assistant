import os
import sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))

if sys.stdout is None:
    log = open("app_log.txt", "w", encoding="utf-8")
    sys.stdout = log
    sys.stderr = log

import gradio as gr
import ingest

startup_message = ingest.sync_folder()

import answer


def chat(message, history):
    return answer.ask(message)


def refresh_answer():
    answer.INDEX = answer.load_index()


def handle_upload(files):
    if not files:
        return "No files received."
    messages = []
    for path in files:
        try:
            messages.append(ingest.add_pdf(path))
        except Exception as e:
            messages.append(f"{os.path.basename(path)}: failed ({e})")
    refresh_answer()
    return "\n".join(messages)


def rescan():
    message = ingest.sync_folder()
    refresh_answer()
    return message


def list_library():
    sources = sorted({item["source"] for item in ingest.load_index()})
    if not sources:
        return "Library is empty. Drop a datasheet PDF to start."
    return "In the library:\n" + "\n".join("- " + s for s in sources)


with gr.Blocks(title="Datasheet Assistant") as demo:
    gr.Markdown("# Datasheet Assistant")
    with gr.Row():
        with gr.Column(scale=1):
            drop = gr.File(
                label="Drag datasheet PDFs here",
                file_types=[".pdf"],
                file_count="multiple",
            )
            status = gr.Textbox(label="Status", lines=6,
                                interactive=False, value=startup_message)
            rescan_btn = gr.Button("Rescan datasheets folder")
            library_btn = gr.Button("Show library")
        with gr.Column(scale=3):
            gr.ChatInterface(fn=chat)

    drop.upload(handle_upload, inputs=drop, outputs=status)
    rescan_btn.click(rescan, outputs=status)
    library_btn.click(list_library, outputs=status)


if __name__ == "__main__":
    import webview

    demo.launch(prevent_thread_lock=True, inbrowser=False)
    webview.create_window(
        "Datasheet Assistant",
        demo.local_url,
        width=1250,
        height=850,
    )
    webview.start()
    os._exit(0)
