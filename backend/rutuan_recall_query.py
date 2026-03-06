import json
from rutuan_wen import query_vector_store

JSON_PATH = r"/home/zutnlp203/zqh/baishitong/backend/rudang/qa_output.json"
INDEX_PATH = r"/home/zutnlp203/zqh/baishitong/backend/rudang"

def keyword_recall(query, json_path=JSON_PATH, top_k=3):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    results = []
    for item in data:
        if query in item.get('query', '') or query in item.get('answer', ''):
            results.append({
                "content": f"query: {item.get('query', '')}\nanswer: {item.get('answer', '')}",
                "metadata": {"query": item.get("query", "")},
                "similarity_score": None
            })
        if len(results) >= top_k:
            break
    return results

def rutuan_recall_answer(query, semantic_k=7, keyword_k=3):
    """
    多路召回主接口，用户只需传入query即可获得综合结果。
    返回：list，每个元素为dict，包含content/metadata/similarity_score
    """
    semantic_results = query_vector_store(query, faiss_index_path=INDEX_PATH, top_k=semantic_k)
    keyword_results = keyword_recall(query, json_path=JSON_PATH, top_k=keyword_k)
    all_results = []
    seen = set()
    for r in semantic_results + keyword_results:
        key = r['content']
        if key not in seen:
            all_results.append(r)
            seen.add(key)

    return all_results[:2]

if __name__ == "__main__":
    query = input("请输入查询内容: ")
    results = rutuan_recall_answer(query)
    print(f"\n综合召回结果（共{len(results)}条）：")
    for i, result in enumerate(results, 1):
        print(f"\n结果 {i}:")
        print(f"  内容 (前200字符): {result['content'][:200]}...")
        print(f"  元数据: {result['metadata']}")
        if result['similarity_score'] is not None:
            print(f"  相似度得分: {result['similarity_score']:.4f}") 