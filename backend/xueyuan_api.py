from flask import Flask, request, jsonify
from agent import run_agent
app = Flask(__name__)

# 在服务启动时初始化agent
print("⏳ 正在初始化Agent...")
#agent = get_agent()
print("✅ Agent初始化完成")

@app.route('/api/status', methods=['GET'])
def check_status():
    """检查服务状态"""
    return jsonify({
        'status': 'running',
        'message': 'Service is up and running'
    })

@app.route('/api/query', methods=['POST'])
def handle_query():
    try:
        data = request.get_json()
        query = data.get('query', '')
        print(f"✅ 收到 query：{query}")

        # 使用已初始化的agent处理请求
        response = run_agent(query)
        #response = f"你问的是：{query}"
        return jsonify({
            'status': 'success',
            'query': query,
            'response': response
        })

    except Exception as e:
        print("❌ 异常:", e)
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    print("✅ Flask 后端启动中，监听 0.0.0.0:5005")
    app.run(host='0.0.0.0', port=5050, debug=False)
