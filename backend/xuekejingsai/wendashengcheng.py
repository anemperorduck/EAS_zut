import json
from langchain_openai import ChatOpenAI
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm
import threading

def initialize_llm():
    return ChatOpenAI(
        openai_api_base="https://chatapi.littlewheat.com/v1",
        openai_api_key="sk-DgMNurbu7w3ZtJaV1jPpTD5SGS9XugLnnfGp0Lm6dDn4Tk5O",
        model="gpt-4o",
        temperature=0
    )

def generate_question(llm, answer):
    prompt = f"基于以下内容，生成一个简洁的问题，问题应能引导出该内容的完整回答：\n\n{answer}\n\n问题："
    try:
        response = llm.invoke(prompt)
        question = response.content.strip()
        if question.startswith("问题："):
            question = question[3:].strip()
        return question
    except Exception as e:
        print(f"Error generating question for answer: {answer[:50]}... Error: {str(e)}")
        return "未能生成问题"

def process_item(item, llm):
    answer = item.get("answer", "")
    if not answer:
        return None
    question = generate_question(llm, answer)
    return {
        "query": question,
        "answer": answer
    }

def generate_qa_from_json(input_json_file, output_json_file, num_threads=20):
    # Initialize LLM
    llm = initialize_llm()
    
    # Thread-safe list for results
    qa_data = []
    lock = threading.Lock()
    
    # Read input JSON
    try:
        with open(input_json_file, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        # Process items with thread pool and progress bar
        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            # Create tqdm progress bar
            progress = tqdm(total=len(data), desc="Generating QA pairs")
            
            # Submit tasks
            futures = [executor.submit(process_item, item, llm) for item in data]
            
            # Collect results
            for future in futures:
                result = future.result()
                if result:
                    with lock:
                        qa_data.append(result)
                progress.update(1)
            
            progress.close()
        
        # Write to output JSON file
        with open(output_json_file, 'w', encoding='utf-8') as file:
            json.dump(qa_data, file, ensure_ascii=False, indent=4)
        
        print(f"Successfully generated QA pairs and saved to {output_json_file}")
        
    except FileNotFoundError:
        print(f"Error: Input file {input_json_file} not found")
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in {input_json_file}")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    input_json_file = r"/home/zutnlp203/zqh/baishitong/backend/xuekejingsai/竞赛信息_output.json"
    output_json_file = r"/home/zutnlp203/zqh/baishitong/backend/xuekejingsai/js_output.json"
    generate_qa_from_json(input_json_file, output_json_file, num_threads=20)