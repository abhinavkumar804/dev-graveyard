DEV GRAVEYARD — WINDOWS पर चलाने का तरीका

जरूरी: Python 3.11 या नया इंस्टॉल होना चाहिए।

1. ZIP फाइल को Extract करें।
2. Extract किए गए dev_graveyard_source फोल्डर को खोलें।
3. फोल्डर के ऊपर address bar में cmd लिखकर Enter दबाएँ।
4. ये कमांड एक-एक करके चलाएँ:

   py --version
   py -m venv .venv
   .venv\Scripts\activate
   py -m pip install -r requirements.txt
   py -m uvicorn main:app --reload

5. CMD खुला रहने दें।
6. Chrome में http://127.0.0.1:8000 खोलें।

अगर 'py' कमांड काम न करे, तो Python इंस्टॉल करें और इंस्टॉलेशन के समय
"Add Python to PATH" विकल्प चुनें।

इस डेमो में प्रोजेक्ट देखना, खोज करना, नया प्रोजेक्ट जोड़ना, विवरण देखना,
और Orphaned/Adopted status बदलना उपलब्ध है। यह demo adoption repository
ownership सत्यापित नहीं करता और इसमें login/GitHub OAuth शामिल नहीं है।
