# app_smart.py - Interactive & Personal SMU ICT Chatbot
from flask import Flask, request, jsonify, session
from flask_cors import CORS
import logging
import re
import json
import time
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'smu-chatbot-secret-key-change-in-production'
CORS(app)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================
# KNOWLEDGE BASE WITH CONTEXT
# ============================================================

# Department contacts with detailed info
DEPARTMENTS = {
    "stss": {
        "name": "Student Technical Support Services (STSS)",
        "location": "Natural Sciences Building (NSB), Basement",
        "email": "ICTstudent_support@swave.smu.ac.za",
        "phone": "012 521 5768/5988",
        "hours": "07:30 - 19:30 (Monday-Friday)",
        "staff": {
            "manager": "Mr. Andrew Leso",
            "tech": ["Mr. Kenny Sibiya", "Mr. Thabo Mokoena"],
            "admin": "Ms. Lerato Khumalo"
        },
        "services": ["Password reset", "WiFi issues", "Software installation", 
                    "Hardware diagnostics", "Virus removal", "Account unlocks"],
        "emergency_contact": "012 521 5999 (After hours)"
    },
    "miaavs": {
        "name": "MIAAVS (Media & Audio-Visual Services)",
        "location": "Library Building, Basement",
        "email": "miaavs@smu.ac.za",
        "phone": "012 521 4541/5634",
        "hours": "08:00 - 17:00 (Monday-Friday)",
        "staff": {
            "manager": "Ms Nicolette Jordaan (Ext: 5642)",
            "admin": "Ms. Gertrude Ramabu (Ext: 4541/5634)"
        },
        "services": ["Printing", "Scanning", "Laminating", "Audio-Visual equipment",
                    "Medical illustrations", "Photography", "Video recording"]
    },
    "elearning": {
        "name": "E-Learning Support",
        "location": "Online / ICT Building",
        "email": "students.elearningsupport@swave.smu.ac.za",
        "phone": "012 521 3982/3896",
        "hours": "08:00 - 16:30 (Monday-Friday)",
        "staff": {
            "manager": "Dr. Sarah Mkhize",
            "admin": "Mr. Peter Ndlovu"
        },
        "services": ["Blackboard", "Student Portal", "Online exams", 
                    "Virtual classrooms", "Learning management"]
    },
    "general": {
        "name": "ICT General Support",
        "location": "ICT Office, Admin Building",
        "email": "ict@smu.ac.za",
        "phone": "012 521 4000",
        "hours": "08:00 - 16:30 (Monday-Friday)",
        "staff": {
            "director": "Prof. David Smith",
            "admin": "Ms. Zanele Nkosi"
        },
        "services": ["Policy inquiries", "IT procurement", "Network infrastructure",
                    "Security", "Data management"]
    }
}

# Lab information
LABS = {
    "bms": {"name": "BMS Building Computer Lab", "capacity": 60, "hours": "07:30-18:00", "software": "Office, SPSS, MATLAB"},
    "dental": {"name": "Dental Building Lab", "capacity": 30, "hours": "07:30-18:00", "software": "Office, Statistical packages"},
    "library": {"name": "Library Main Lab", "capacity": 80, "hours": "07:30-18:00", "software": "Full suite"},
    "nsb": {"name": "NSB STSS Lab", "capacity": 40, "hours": "07:30-19:30", "software": "Full suite + specialized"},
    "residence": {"name": "Residence 2B Study Hall", "capacity": 50, "hours": "24/7", "software": "Basic office suite"}
}

# Emergency/Issue escalation matrix
ESCALATION = {
    "urgent": {
        "network_down": {"department": "stss", "priority": "HIGH", "response_time": "15 minutes"},
        "exam_issue": {"department": "elearning", "priority": "URGENT", "response_time": "5 minutes"},
        "security_breach": {"department": "general", "priority": "CRITICAL", "response_time": "Immediate"}
    }
}

# ============================================================
# USER SESSION MANAGEMENT
# ============================================================

user_sessions = {}
ticket_counter = 1000

def get_user_session(user_id):
    """Get or create user session"""
    if user_id not in user_sessions:
        user_sessions[user_id] = {
            "name": None,
            "student_id": None,
            "department": None,
            "conversation_history": [],
            "context": {},
            "ticket_id": None,
            "sentiment": "neutral",
            "last_interaction": datetime.now()
        }
    return user_sessions[user_id]

def generate_ticket():
    """Generate unique ticket number"""
    global ticket_counter
    ticket_counter += 1
    return f"SMU-{datetime.now().year}-{str(ticket_counter).zfill(4)}"

# ============================================================
# NATURAL LANGUAGE PROCESSING (Simple but effective)
# ============================================================

def extract_intent(text):
    """Extract user intent from question"""
    text = text.lower()
    
    # Keywords mapping
    intents = {
        "password_reset": ["password", "reset", "login", "can't log", "forgot", "locked out", "account"],
        "wifi": ["wifi", "internet", "network", "connect", "connection", "slow internet", "can't connect"],
        "print": ["print", "printer", "scan", "laminate", "copy", "copying", "printing"],
        "lab": ["lab", "computer lab", "study", "where is", "location", "bms", "dental", "library"],
        "blackboard": ["blackboard", "portal", "e-learning", "elearn", "course", "grade", "assignment"],
        "software": ["software", "install", "office", "excel", "word", "powerpoint", "spss", "matlab"],
        "contact": ["contact", "email", "phone", "number", "call", "reach", "who", "get hold"],
        "hardware": ["laptop", "computer", "device", "hardware", "keyboard", "mouse", "screen", "charger"],
        "hours": ["hours", "open", "time", "when", "closing", "operating"],
        "policy": ["policy", "rule", "allowed", "can't", "not allowed", "regulation"],
        "emergency": ["emergency", "urgent", "help", "immediate", "right now", "critical"],
        "meeting": ["appointment", "meeting", "see", "consult", "discuss"],
        "exam": ["exam", "test", "assessment", "quiz", "online exam"],
        "safety": ["virus", "malware", "security", "antivirus", "hack"],
        "backup": ["backup", "save", "lost data", "recover"],
        "general": ["help", "support", "assistance", "assist", "guide"]
    }
    
    # Check each intent
    for intent, keywords in intents.items():
        for keyword in keywords:
            if keyword in text:
                return intent
    
    return "general"

def extract_entities(text):
    """Extract key information from question"""
    entities = {
        "name": None,
        "student_id": None,
        "department": None,
        "location": None,
        "time": None
    }
    
    # Try to find name (basic pattern)
    name_pattern = r"(?:my name is|i am|i'm|name is)\s+(\w+)"
    name_match = re.search(name_pattern, text, re.IGNORECASE)
    if name_match:
        entities["name"] = name_match.group(1).capitalize()
    
    # Try to find student number
    id_pattern = r"\b(\d{8}|\d{4}-\d{4})\b"
    id_match = re.search(id_pattern, text)
    if id_match:
        entities["student_id"] = id_match.group(1)
    
    return entities

def determine_department(intent, text):
    """Route to appropriate department"""
    dept_mapping = {
        "password_reset": "stss",
        "wifi": "stss",
        "software": "stss",
        "hardware": "stss",
        "safety": "stss",
        "backup": "stss",
        "print": "miaavs",
        "blackboard": "elearning",
        "exam": "elearning",
        "policy": "general",
        "security": "general",
        "meeting": "general"
    }
    
    # Check for emergency/urgent escalation
    if "emergency" in text.lower() or "urgent" in text.lower():
        if "exam" in text.lower() or "test" in text.lower():
            return "elearning", "URGENT"
        elif "network" in text.lower() or "internet" in text.lower():
            return "stss", "HIGH"
    
    dept = dept_mapping.get(intent, "general")
    return dept, "NORMAL"

# ============================================================
# RESPONSE GENERATION WITH PERSONALITY
# ============================================================

def generate_personalized_response(user_data, intent, entities, text):
    """Generate a personalized, interactive response"""
    
    name = user_data.get("name", "student")
    dept_key, priority = determine_department(intent, text)
    dept = DEPARTMENTS[dept_key]
    
    responses = {
        "password_reset": {
            "response": f"Ah, I see you're having trouble with your password, {name}. 🔑\n\nDon't worry, we can fix this quickly. Here's what you need to do:\n\n1️⃣ Visit the **{dept['name']}** office\n2️⃣ Location: **{dept['location']}**\n3️⃣ Bring your **student card** for identification\n4️⃣ They'll reset your password on the spot\n\n📋 **Details:**\n📧 Email: {dept['email']}\n📞 Phone: {dept['phone']}\n🕐 Hours: {dept['hours']}\n\n💡 **Tip:** For security, we recommend creating a password with at least 8 characters including numbers and special symbols.",
            "ticket": True,
            "follow_up": "Would you like me to email you a reminder with these details?"
        },
        "wifi": {
            "response": f"WiFi issues are frustrating, {name}! 🌐 Let's get you connected.\n\n✅ **Quick Troubleshooting:**\n• Restart your device\n• Ensure WiFi is turned on\n• Check if you're in range\n• Verify your student credentials\n\n🏢 **For further assistance:**\nVisit the **{dept['name']}** office\n📍 Location: {dept['location']}\n📧 Email: {dept['email']}\n📞 Phone: {dept['phone']}\n\n⚠️ **Remember:** Your device must have antivirus software to connect to the network.",
            "ticket": False,
            "follow_up": "Have you tried restarting your device yet?"
        },
        "lab": {
            "response": f"Great question, {name}! We have several computer labs available:\n\n🏫 **Lab Locations:**\n• **BMS Building** (Capacity: 60) - Hours: {LABS['bms']['hours']}\n• **Dental Building** (Capacity: 30) - Hours: {LABS['dental']['hours']}\n• **Library** (Capacity: 80) - Hours: {LABS['library']['hours']}\n• **NSB** (Capacity: 40) - Hours: {LABS['nsb']['hours']}\n• **Residence 2B** (24/7 Study Hall) - Hours: {LABS['residence']['hours']}\n\n💻 **Software Available:** Office Suite, SPSS, MATLAB, and more.\n\n⚠️ **Lab Rules:**\n• No food or drinks\n• No tampering with hardware\n• Respect other users\n• Save your work frequently!",
            "ticket": False,
            "follow_up": "Which lab is closest to you? I can provide directions."
        },
        "print": {
            "response": f"Printing services are available at **{dept['name']}**, {name}!\n\n📍 **Location:** {dept['location']}\n🕐 **Hours:** {dept['hours']}\n\n📋 **Services:**\n• Black & White printing\n• Color printing\n• Scanning\n• Laminating\n• Large format printing (A3+)\n\n📧 Email: {dept['email']}\n📞 Phone: {dept['phone']}\n\n💡 **Note:** Large prints (A3+) require 24-hour processing. Prices vary based on size and color.",
            "ticket": False,
            "follow_up": "What size document do you need to print? I can give you pricing info."
        },
        "blackboard": {
            "response": f"Need help with Blackboard, {name}? 📚 I can help!\n\n🔧 **Common Issues:**\n• Forgot password? Contact {dept['name']}\n• Course not showing? Check registration status\n• Assignment upload issues? Check file format\n• Quiz problems? Contact your lecturer\n\n🏢 **Get Support:**\n📧 Email: {dept['email']}\n📞 Phone: {dept['phone']}\n🕐 Hours: {dept['hours']}\n\n📌 **Pro Tip:** Always use Google Chrome or Firefox for best Blackboard experience.",
            "ticket": False,
            "follow_up": "Is this for an assignment or exam? I can escalate accordingly."
        },
        "general": {
            "response": f"Hi {name}! 👋 I'm here to help you navigate ICT services at SMU.\n\n**I can help you with:**\n🔑 Password reset\n🌐 WiFi connection\n🏫 Lab locations\n📚 Blackboard support\n🖨️ Printing services\n💻 Software assistance\n📧 Email setup\n🔒 Security issues\n\n**Or just ask me anything about SMU ICT!**\n\nWhich of these would you like to know more about?",
            "ticket": False,
            "follow_up": "What's your main concern today? I'll make sure you get the right help."
        }
    }
    
    # Get response for intent, or fallback to general
    response_data = responses.get(intent, responses["general"])
    
    # Add department info
    if dept_key != "general":
        response_data["response"] += f"\n\n📋 **Referral Information:**\n🏢 Department: {dept['name']}\n📍 Location: {dept['location']}\n📧 Email: {dept['email']}\n📞 Phone: {dept['phone']}\n🕐 Hours: {dept['hours']}"
        
        if dept.get("staff"):
            staff_info = "\n".join([f"• {k}: {v}" for k, v in dept["staff"].items() if isinstance(v, str)])
            if staff_info:
                response_data["response"] += f"\n\n👥 **Contact Person:**\n{staff_info}"
    
    return response_data, dept_key

# ============================================================
# FLASK API ROUTES
# ============================================================

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy",
        "version": "2.0",
        "features": ["personalized", "context-aware", "multi-department"],
        "active_sessions": len(user_sessions)
    })

@app.route('/chat', methods=['POST'])
def chat():
    """Main interactive chat endpoint"""
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({"error": "Missing 'message' field"}), 400
        
        user_id = data.get('user_id', 'anonymous')
        message = data['message']
        user_session = get_user_session(user_id)
        
        # Update conversation history
        user_session['conversation_history'].append({
            "timestamp": datetime.now().isoformat(),
            "role": "user",
            "content": message
        })
        
        # Extract intent and entities
        intent = extract_intent(message)
        entities = extract_entities(message)
        
        # Update session with extracted info
        if entities.get('name'):
            user_session['name'] = entities['name']
        
        logger.info(f"User: {user_id}, Intent: {intent}, Entities: {entities}")
        
        # Generate personalized response
        response_data, dept_key = generate_personalized_response(
            user_session, intent, entities, message
        )
        
        # Generate ticket if needed
        ticket = None
        if response_data.get('ticket', False):
            ticket = generate_ticket()
            user_session['ticket_id'] = ticket
            response_data['response'] += f"\n\n🎫 **Your Reference Number:** {ticket}\nPlease save this for follow-ups."
        
        # Track session
        user_session['last_interaction'] = datetime.now()
        user_session['context']['last_intent'] = intent
        
        # Add follow-up question
        follow_up = response_data.get('follow_up', 'Would you like more details or have other questions?')
        
        # Prepare response
        bot_response = {
            "message": response_data['response'],
            "intent": intent,
            "department": dept_key,
            "department_name": DEPARTMENTS[dept_key]['name'],
            "follow_up": follow_up,
            "ticket": ticket,
            "user_name": user_session['name'] or "student",
            "suggested_actions": get_suggested_actions(intent),
            "session_id": user_id,
            "timestamp": datetime.now().isoformat()
        }
        
        # Add to history
        user_session['conversation_history'].append({
            "timestamp": datetime.now().isoformat(),
            "role": "bot",
            "content": bot_response['message']
        })
        
        return jsonify(bot_response)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({"error": "Internal server error", "message": str(e)}), 500

def get_suggested_actions(intent):
    """Return context-aware quick actions"""
    actions = {
        "password_reset": ["Reset Password", "Check Account Status", "Update Security"],
        "wifi": ["WiFi Setup Guide", "Check Connectivity", "Find Hotspots"],
        "lab": ["Lab Locations", "Check Availability", "Book Computer"],
        "print": ["Print Prices", "Submit Print Job", "Check Queue"],
        "blackboard": ["Check Grades", "Submit Assignment", "Access Course"],
        "general": ["Contact Support", "View Policies", "Book Appointment"]
    }
    return actions.get(intent, actions["general"])

@app.route('/reset', methods=['POST'])
def reset_session():
    """Reset user session"""
    data = request.get_json()
    user_id = data.get('user_id', 'anonymous')
    if user_id in user_sessions:
        del user_sessions[user_id]
    return jsonify({"status": "session_reset", "message": "Your session has been reset"})

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get chatbot statistics"""
    return jsonify({
        "active_sessions": len(user_sessions),
        "total_interactions": sum(len(s['conversation_history']) for s in user_sessions.values()),
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)