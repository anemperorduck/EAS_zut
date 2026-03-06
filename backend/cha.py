import torch
import os
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS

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

def query_faiss_vector_store(query, top_k=3):
    """
    查询FAISS向量存储，返回与输入查询最相关的文档片段。
    
    参数:
        query (str): 用户的提问
        top_k (int): 返回的最相关文档数量，默认为3
    
    返回:
        list: 包含匹配文档的列表，每个元素是一个字典，包含内容、元数据和相似度得分
    """
    try:
        # 检查输入查询是否有效
        if not query or not isinstance(query, str):
            return []

        # 检查FAISS索引是否存在
        if not check_faiss_index_exists():
            return []

        # 加载FAISS向量存储
        vector_store = FAISS.load_local(
            FAISS_INDEX_PATH,
            embeddings,
            allow_dangerous_deserialization=True
        )

        # 执行相似性搜索
        results = vector_store.similarity_search_with_score(query, k=top_k)

        # 格式化输出
        output = []
        for doc, score in results:
            output.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "similarity_score": float(score)  # 相似度得分（越小越相关）
            })

        return output

    except Exception as e:
        return []