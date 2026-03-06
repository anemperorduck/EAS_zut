from huggingface_hub import snapshot_download

snapshot_download(
    repo_id="BAAI/bge-large-zh-v1.5",
    local_dir="/home/zutnlp203/zqh/baishitong/bge-large-zh-v1.5",
    local_dir_use_symlinks=False  # 建议加这个，避免软连接在 Linux 不通用
)
