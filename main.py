from flask import Flask, jsonify, render_template, request

from config import DEFAULT_TOP_K, FLASK_DEBUG, FLASK_HOST, FLASK_PORT
from response_LLM import answer_query_with_llm

app = Flask(__name__, template_folder='templates', static_folder='static')

# Store conversation history
conversation_history = []

@app.route('/')
def index():
    """Render the main chat interface"""
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat requests and return AI responses"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Add user message to history
        conversation_history.append({
            'role': 'user',
            'content': user_message
        })
        
        # Get answer from RAG system
        answer, retrieved_chunks = answer_query_with_llm(user_message, top_k=DEFAULT_TOP_K)
        
        # Add assistant response to history
        conversation_history.append({
            'role': 'assistant',
            'content': answer
        })
        
        # Extract chunk metadata for frontend display
        sources = [
            {
                'chunk_id': chunk['chunk_id'],
                'policy_title': chunk['policy_title'],
                'section_name': chunk['section_name'],
                'page_number': chunk['page_number'],
                # 'similarity': round(chunk['similarity'], 3)
            }
            for chunk in retrieved_chunks
        ]
        
        return jsonify({
            'response': answer,
            'sources': sources,
            'history': conversation_history
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history"""
    return jsonify({'history': conversation_history}), 200

@app.route('/api/clear', methods=['POST'])
def clear_history():
    """Clear conversation history"""
    global conversation_history
    conversation_history = []
    return jsonify({'message': 'History cleared'}), 200

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'CompanyBrain HR Assistant is running'}), 200

if __name__ == "__main__":
    app.run(debug=FLASK_DEBUG, host=FLASK_HOST, port=FLASK_PORT)