import torch
import os
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.text_splitter import CharacterTextSplitter
from langchain.document_loaders import TextLoader
import json
from langchain.schema import Document

# 设备设置
device = "cuda" if torch.cuda.is_available() else "cpu"
#print(f"使用设备: {device}")

# 加载嵌入模型
embed_model_name = r"BAAI/bge-large-zh-v1.5"
embeddings = HuggingFaceEmbeddings(
    model_name=embed_model_name,
    model_kwargs={"device": device},
    encode_kwargs={"normalize_embeddings": True}
)
#print(f"嵌入模型 {embed_model_name} 已加载")

def create_index_from_file(file_path, index_path):
    """
    从文本文件创建FAISS索引并保存
    
    参数:
        file_path (str): 文本文件路径
        index_path (str): 索引保存路径
    """
    try:
        # 加载文本文件
        loader = TextLoader(file_path, encoding='utf-8')
        documents = loader.load()
        
        # 文本分割 
        text_splitter = CharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separator="\n"
        )
        texts = text_splitter.split_documents(documents)
        
        # 创建向量存储
        vector_store = FAISS.from_documents(texts, embeddings)
        
        # 保存向量存储
        vector_store.save_local(index_path)
       # print(f"索引已成功创建并保存到: {index_path}")
        return True
    except Exception as e:
        #print(f"创建索引时出错: {str(e)}")
        return False

def create_index_from_json(json_path, index_path):
    """
    从json文件创建FAISS索引并保存
    参数:
        json_path (str): json文件路径
        index_path (str): 索引保存路径
    """
    try:
        os.makedirs(index_path, exist_ok=True)  # 自动创建目录
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # 构建文档对象
        documents = []
        for item in data:
            content = f"query: {item.get('query', '')}\nanswer: {item.get('answer', '')}"
            documents.append(Document(page_content=content, metadata={"query": item.get("query", "")}))
        # 创建向量库
        vector_store = FAISS.from_documents(documents, embeddings)
        vector_store.save_local(index_path)
        #print(f"索引已成功创建并保存到: {index_path}")
        return True
    except Exception as e:
        #print(f"创建索引时出错: {str(e)}")
        return False

# 检查FAISS索引文件是否存在
def check_faiss_index_exists(faiss_index_path):
    index_file = os.path.join(faiss_index_path, "index.faiss")
    return os.path.isfile(index_file) and os.path.exists(faiss_index_path)

# 查询向量存储的接口函数
def query_vector_store(query, faiss_index_path=r"H:\nlp\xiangmu\buluofen", top_k=3):
    """
    查询FAISS向量存储，返回与输入词最相关的文档片段。
    
    参数:
        query (str): 要查询的词、短语或句子
        faiss_index_path (str): FAISS向量存储的路径，默认为
        top_k (int): 返回的最相关文档数量，默认为5
    
    返回:
        list: 包含匹配文档的列表，每个元素是一个字典，包含内容、元数据和相似度得分
    """
    try:
        # 检查FAISS索引是否存在
        if not check_faiss_index_exists(faiss_index_path):
            #print(f"FAISS索引不存在: {faiss_index_path}")
            return []
        
        # 加载FAISS向量存储
        vector_store = FAISS.load_local(
            faiss_index_path,
            embeddings,
            allow_dangerous_deserialization=True
        )
        #print(f"已加载向量存储: {faiss_index_path}")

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
        
        #print(f"查询 '{query}' 返回 {len(output)} 个结果")
        return output
    
    except Exception as e:
        #print(f"查询向量存储时出错: {str(e)}")
        return []

if __name__ == "__main__":
    json_path = r"/home/zutnlp203/zqh/baishitong/backend/rudang/qa_output.json"
    index_path = r"/home/zutnlp203/zqh/baishitong/backend/rudang"
    if create_index_from_json(json_path, index_path):
        print("索引创建成功！")
    else:
        print("索引创建失败！")