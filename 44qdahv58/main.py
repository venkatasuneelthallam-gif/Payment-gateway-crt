from flask import Flask,jsonify,request,g
from pymongo import MongoClient
from bcrypt import hashpw, gensalt,checkpw
from functools import wraps
import jwt
import time
app=Flask(__name__)
app.config["SECRET_KEY"]="iambatman"
# Authentication decorator
def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid authorization header"}), 401
        token = auth_header.split(" ")[1]
        try:
            claims = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            g.user_claims = claims
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token validation failed"}), 401
        return f(*args, **kwargs)
    return decorated_function
def role_auth(req_role):
    def decorator(f):
        @wraps(f)
        def decorated(*args,**kwargs):
            user_role=g.user_claims.get['role']
            if user_role!=req_role:
                return jsonify({"message":"Access Denied","role":g.user_claims.get("role")})
            return f(*args, **kwargs)
        return decorated
    return decorator

client=MongoClient('mongodb+srv://venkatasuneelthallam_db_user:suneel076@cluster0.0daj34e.mongodb.net/?appName=Cluster0')
db=client["jwt-CRT"]
user_collection=db["users"]
@app.route('/signup',methods=['POST'])
def signup():
    data=request.get_json();
    #user=data.get("email")
    #user_collection.find_one({"email":user})
    #if user:
     #   return "Already Registered"
    hashed_password = hashpw(data.get("password").encode('utf-8'), gensalt())
    new_user={
        "name":data.get("name"),
        "email":data.get("email"),
        "password":hashed_password,
        "role":data.get("role","user")
    }
    user_collection.insert_one(new_user)
    return "Users Inserted Succesfully"
@app.route('/login',methods=['POST'])
def login():
    data=request.get_json();
    email=data.get("email")
    password=data.get("password")
    user=user_collection.find_one({"email":email})
    if not user:
        return jsonify({"message":"Invalid user"})
    matached_pass = checkpw(password.encode('utf-8'), user["password"])
    if not matached_pass:
        return jsonify({"message":"invalid password"})
    payload={
        "name":user["name"],
        "email":email,
        "role":"user",
        "exp":int(time.time())+360000
    }  
    token=jwt.encode(
        payload,
        app.config["SECRET_KEY"],
        algorithm="HS256"
    )
    return jsonify({"message":"login successfull","token":token})
@app.route('/')
def home():
    return "Hello"
@app.route('/profile')
@require_auth
def profile():
    user_name = g.user_claims.get("name")
    return jsonify({
        "message": "WELCOME TO PROFILE",
        "name": user_name
    })
if __name__=="__main__":
    app.run(debug=True)


