from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "version": "1.0"})

@app.route('/ask', methods=['POST', 'GET'])
def ask():
    if request.method == 'GET':
        return jsonify({"message": "Send POST request with 'question' field"})
    
    try:
        data = request.get_json()
        print("Received:", data)
        
        if not data:
            return jsonify({"error": "No data"}), 400
        
        question = data.get('question', '')
        print("Question:", question)
        
        # Simple responses
        if 'password' in question.lower() or 'reset' in question.lower():
            answer = "🔑 Password Reset: Visit STSS Office at NSB Basement. Email: ICTstudent_support@swave.smu.ac.za, Phone: 012 521 5768/5988"
        elif 'lab' in question.lower() or 'where' in question.lower():
            answer = "📍 Computer Labs: BMS Building, Dental Building, Library, NSB, Residence 2B (24/7)"
        elif 'wifi' in question.lower() or 'internet' in question.lower():
            answer = "🌐 WiFi Help: Visit STSS Office at NSB Basement. Email: ICTstudent_support@swave.smu.ac.za, Phone: 012 521 5768/5988"
        elif 'blackboard' in question.lower() or 'elearn' in question.lower():
            answer = "📚 Blackboard Support: Contact E-Learning Support. Email: students.elearningsupport@swave.smu.ac.za, Phone: 012 521 3982/3896"
        elif 'print' in question.lower() or 'printer' in question.lower():
            answer = "🖨️ Printing Services: Visit MIAAVS at Library Basement. Email: miaavs@smu.ac.za, Phone: 012 521 4541/5634"
        elif 'contact' in question.lower() or 'email' in question.lower():
            answer = "📞 ICT Support Contacts: STSS: ICTstudent_support@swave.smu.ac.za | MIAAVS: miaavs@smu.ac.za | E-Learning: students.elearningsupport@swave.smu.ac.za"
        else:
            answer = "👋 I can help with: Password reset, Lab locations, WiFi help, Blackboard support, Printing services, Contact information"
        
        return jsonify({
            "message": answer,
            "answer": answer,
            "department": "General",
            "department_name": "ICT Support"
        })
        
    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    return ask()

if __name__ == '__main__':
    print("🚀 Starting SMU ICT Chatbot...")
    app.run(host='0.0.0.0', port=5000, debug=True)