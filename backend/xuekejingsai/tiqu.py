import json
import re

def extract_articles_to_json(input_file, output_file):
    # Initialize the JSON structure as a list of articles
    data = []
    current_article = None
    current_article_content = []
    
    # Regex pattern for articles
    article_pattern = r'^第[一二三四五六七八九十]+条\s+(.+)$'
    
    try:
        with open(input_file, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                
                # Check for article
                article_match = re.match(article_pattern, line)
                if article_match:
                    if current_article and current_article_content:
                        # Save previous article with merged answer field
                        data.append({
                            "answer": f"{current_article} {' '.join(current_article_content)}"
                        })
                    current_article = article_match.group(0)  # Keep full "第一条"
                    current_article_content = [article_match.group(1)]
                    continue
                
                # Add content to current article
                if current_article:
                    current_article_content.append(line)
            
            # Save the last article
            if current_article and current_article_content:
                data.append({
                    "answer": f"{current_article} {' '.join(current_article_content)}"
                })
        
        # Write to JSON file
        with open(output_file, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
            
        print(f"Successfully extracted articles to {output_file}")
        
    except FileNotFoundError:
        print(f"Error: Input file {input_file} not found")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    input_file = r"/home/zutnlp203/zqh/baishitong/backend/xuekejingsai/jingsai.txt"
    output_file = r"/home/zutnlp203/zqh/baishitong/backend/xuekejingsai/jingsai_output"
    extract_articles_to_json(input_file, output_file)