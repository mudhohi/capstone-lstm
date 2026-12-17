import gradio as gr
import uvicorn

from main import app as fastapi_app

with gr.Blocks(title="VEKTORIS LSTM API") as demo:
    gr.Markdown(
        "# VEKTORIS — LSTM Inference Service\n"
        "Layanan FastAPI aktif. Endpoint tersedia: `/health`, `/predict`, `/evaluate`, `/fetch-ohlcv`."
    )

# Mount Gradio di /ui agar endpoint FastAPI (/health, /predict, dll.) tetap berada di root path
app = gr.mount_gradio_app(fastapi_app, demo, path="/ui")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860)
