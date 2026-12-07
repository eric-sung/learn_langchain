from modelscope.hub.snapshot_download import snapshot_download
model_dir = snapshot_download("damo/nlp_corom_sentence-embedding_chinese-base", local_dir="./corom-base")
