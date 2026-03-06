import torch
import os
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.schema import Document

# 设备设置
device = "cuda" if torch.cuda.is_available() else "cpu"

# 加载嵌入模型
embed_model_name = r"BAAI/bge-large-zh-v1.5"
embeddings = HuggingFaceEmbeddings(
    model_name=embed_model_name,
    model_kwargs={"device": device},
    encode_kwargs={"normalize_embeddings": True}
)

# 硬编码的FAISS索引路径
FAISS_INDEX_PATH = r"/home/zutnlp203/zqh/baishitong/backend/wenda"

def check_faiss_index_exists():
    """检查FAISS索引文件是否存在"""
    index_file = os.path.join(FAISS_INDEX_PATH, "index.faiss")
    return os.path.isfile(index_file) and os.path.exists(FAISS_INDEX_PATH)

def add_string_to_faiss(input_string, metadata=None):
    """
    将输入字符串添加到FAISS索引
    
    参数:
        input_string (str): 要添加的字符串
        metadata (dict, optional): 可选的元数据，默认为None
    
    返回:
        bool: 添加是否成功
    """
    try:
        # 检查输入字符串是否有效
        if not input_string or not isinstance(input_string, str):
            return False

        # 创建Document对象
        doc_metadata = metadata if metadata is not None else {}
        document = Document(page_content=input_string, metadata=doc_metadata)

        # 检查FAISS索引是否存在
        if check_faiss_index_exists():
            # 加载现有向量存储
            vector_store = FAISS.load_local(
                FAISS_INDEX_PATH,
                embeddings,
                allow_dangerous_deserialization=True
            )
            # 添加新文档
            vector_store.add_documents([document])
        else:
            # 如果索引不存在，创建新的向量存储
            vector_store = FAISS.from_documents([document], embeddings)

        # 保存更新后的向量存储
        vector_store.save_local(FAISS_INDEX_PATH)
        return True
    except Exception as e:
        return False