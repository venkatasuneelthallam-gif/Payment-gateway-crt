from flask import Flask,jsonify,request,render_template
import razorpay
app=Flask(__name__)
payment_client=razorpay.Client("rzp_test_SuFT7c4tlAXIXQ","jzzGmaGNZVx924PEqYj0knxb")
@app.route('/')
def home():
    return render_template("index.html")
@app.route('/create-order')
def create_order():
    try:
        order = payment_client.order.create({
            "amount": 100000,   # Amount is 10000 paise = ₹100
            "currency": "INR",
            "payment_capture": 1 # Automatically capture payment after authorization
        })
        return jsonify({
            "id": order['id'],
            "amount": order['amount'],
            "currency": order['currency']
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400
if __name__=="__main__":
    app.run(debug=True)