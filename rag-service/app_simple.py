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
        if not data:
            return jsonify({"error": "No JSON data"}), 400
        
        question = data.get('question', '').lower()
        message = data.get('message', question)
        
        # Simple responses
        if 'password' in question or 'reset' in question or 'login' in question:
            answer = "🔑 **Password Reset:**\n\nVisit the STSS Office at NSB Basement with your student card.\n\n📋 **Details:**\n📧 Email: ICTstudent_support@swave.smu.ac.za\n📞 Phone: 012 521 5768/5988\n🕐 Hours: 07:30 - 19:30"
        elif 'lab' in question or 'where' in question or 'location' in question:
            answer = "📍 **Computer Labs:**\n\n• BMS Building (60 seats) - 07:30-18:00\n• Dental Building (30 seats) - 07:30-18:00\n• Library (80 seats) - 07:30-18:00\n• NSB STSS Lab (40 seats) - 07:30-19:30\n• Residence 2B Study Hall - 24/7"
        elif 'wifi' in question or 'internet' in question or 'network' in question:
            answer = "🌐 **WiFi Help:**\n\nVisit STSS Office at NSB Basement.\n\n📋 **Details:**\n📧 Email: ICTstudent_support@swave.smu.ac.za\n📞 Phone: 012 521 5768/5988\n🕐 Hours: 07:30 - 19:30\n\n⚠️ Ensure your device has antivirus software."
        elif 'blackboard' in question or 'elearn' in question or 'portal' in question:
            answer = "📚 **Blackboard Support:**\n\nContact E-Learning Support.\n\n📋 **Details:**\n📧 Email: students.elearningsupport@swave.smu.ac.za\n📞 Phone: 012 521 3982/3896\n🕐 Hours: 08:00 - 16:30"
        elif 'print' in question or 'printer' in question or 'scan' in question:
            answer = "🖨️ **Printing Services:**\n\nVisit MIAAVS at Library Building, Basement.\n\n📋 **Details:**\n📧 Email: miaavs@smu.ac.za\n📞 Phone: 012 521 4541/5634\n🕐 Hours: 08:00 - 17:00"
        elif 'contact' in question or 'email' in question or 'phone' in question:
            answer = "📞 **ICT Support Contacts:**\n\n• STSS Office: ICTstudent_support@swave.smu.ac.za | 012 521 5768/5988\n• MIAAVS: miaavs@smu.ac.za | 012 521 4541/5634\n• E-Learning: students.elearningsupport@swave.smu.ac.za | 012 521 3982/3896"
        else:
            answer = "👋 **I can help with:**\n\n🔑 Password reset\n📍 Lab locations\n🌐 WiFi help\n📚 Blackboard support\n🖨️ Printing services\n📞 Contact information\n\nWhat would you like to know?"
        
        return jsonify({
            "message": answer,
            "answer": answer,
            "department": "General",
            "department_name": "ICT Support"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    return ask()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)