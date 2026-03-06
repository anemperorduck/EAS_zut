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

def check_faiss_index_exists(faiss_index_path):
    """检查FAISS索引文件是否存在"""
    index_file = os.path.join(faiss_index_path, "index.faiss")
    return os.path.isfile(index_file) and os.path.exists(faiss_index_path)

def query_faiss_vector_store(query, index_path, top_k=3):
    """
    查询FAISS向量存储，返回与输入查询最相关的文档片段。
    
    参数:
        query (str): 用户的提问
        index_path (str): FAISS索引保存路径
        top_k (int): 返回的最相关文档数量，默认为3
    
    返回:
        list: 包含匹配文档的列表，每个元素是一个字典，包含内容、元数据和相似度得分
    """
    try:
        # 检查输入查询是否有效
        if not query or not isinstance(query, str):
            return []

        # 检查FAISS索引是否存在
        if not check_faiss_index_exists(index_path):
            return []

        # 加载FAISS向量存储
        vector_store = FAISS.load_local(
            index_path,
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

if __name__ == "__main__":
    # 测试查询功能
    index_path = r"/home/zutnlp203/zqh/baishitong/backend/wenda"
    test_query = "喜欢吃苹果的人是谁？"

    results = query_faiss_vector_store(test_query, index_path, top_k=3)
    
    if results:
        print(f"查询 '{test_query}' 返回 {len(results)} 个结果：")
        for i, result in enumerate(results, 1):
            print(f"\n结果 {i}:")
            print(f"内容: {result['content']}")
            print(f"元数据: {result['metadata']}")
            print(f"相似度得分: {result['similarity_score']:.4f}")
    else:
        print("查询失败或无匹配结果！")