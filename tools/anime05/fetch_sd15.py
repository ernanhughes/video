from huggingface_hub import snapshot_download

snapshot_download(
    "runwayml/stable-diffusion-v1-5",
    local_dir="C:/Projects/video/.tools/anime05/models/sd15",
    ignore_patterns=["*.msgpack", "*.bin"],
)
print("SD15_DONE")
